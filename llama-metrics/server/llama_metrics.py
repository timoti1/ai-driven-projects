#!/usr/bin/env python3
"""llama-metrics: HTTP + MCP metrics for llama-swap-managed inference.
Per-GPU tok/s comes from llama-swap /running (model->port) + per-model /logs/stream (unambiguous engine logs); GPU/CPU/RAM from /sys."""
import glob
import http.client
import json
import os
import re
import socket
import shlex
import signal
import subprocess
import threading
import time
import urllib.parse
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from mcp.server.mcpserver import MCPServer

HTTP_PORT = 8090
MCP_PORT = 8091
SWAP_HOST = "127.0.0.1"
SWAP_PORT = 8080
SWAP_KEY = os.environ.get("LLAMA_SWAP_KEY", "").strip().strip('"').strip("'")


def _swap_headers(extra=None):
    """Headers for llama-swap calls; bearer key required when apiKeys are set."""
    h = dict(extra or {})
    if SWAP_KEY:
        h["Authorization"] = "Bearer " + SWAP_KEY
    return h


def _load_config():
    """Optional config.json next to this file; missing/bad file = defaults."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "config.json")) as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


_CONFIG = _load_config()

RUNNING_POLL_S         = float(_CONFIG.get("running_poll_s", 2.0))            # poll llama-swap /running
MERGE_S                = float(_CONFIG.get("merge_s", 1.0))                   # republish /perf
POLL_S                 = float(_CONFIG.get("poll_s", 3.0))                    # GPU/CPU/RAM refresh
DISCOVER_S             = float(_CONFIG.get("discover_s", 5.0))                # re-scan /proc for backend ports
STREAM_READ_TIMEOUT_S  = float(_CONFIG.get("stream_read_timeout_s", 30.0))    # idle SSE read timeout before reconnect
STREAM_FORCE_RECONNECT_S = float(_CONFIG.get("stream_force_reconnect_s", 120.0))  # hard reconnect cycle; replays are deduped

FRESH_RT_MS       = 5_000   # live gen/pp rate validity window (no stale plateau)
PP_FINAL_PULSE_MS = 2_000   # keep a completed prefill visible briefly alongside its decode
FRESH_PROGRESS_MS = 5_000   # prefill progress/ETA validity window
SLOT_STALL_MS     = 8_000   # active slot with no prompt/decode progress this long is stalled
FRESH_FINAL_MS    = 60_000  # per-request finals hold window
FRESH_MTP_MS      = 120_000 # draft-acceptance hold window

WATCHDOG_S      = 15.0        # follower-thread liveness check
GPU_BUSY_UTIL   = 5.0
NVIDIA_SMI      = "nvidia-smi"
SYS_CACHE_TTL_S = 3.0         # TTL for expensive subprocess reads (sudo RAPL, nvidia-smi)
MAX_BODY        = 1048576     # cap on upstream response bodies (1 MiB)

BACKEND_BASENAMES = {"llama-server", "llama_server", "vllm", "llama"}

# ---- published state ----
perf = {
    "gen": 0.0, "pp": 0.0, "source": "none",
    "mtp": 0.0, "mtp_valid": False,
    "model": None,
    "unattributed": [],
    "last_activity": 0, "last_gpu_busy": 0, "updated_at": 0,
}
gpu = {"gpus": [], "updated_at": 0}
sysinfo = {
    "cpu": 0.0, "cpu_cores": [],
    "ram_used": 0, "ram_total": 0,
    "cpu_temp": None, "cpu_power": None,
    "updated_at": 0,
}

_lock = threading.RLock()  # reentrant: handlers may call helpers that lock again
_cpu_prev = {}             # per-core load deltas for _read_cpu
_backends = {}      # port -> {"pid", "gpu", "cmd"} (process-derived GPU map)
_running = {}       # model_id -> {"port", "state", "description", "cmd", "seen_at"}
_streams = {}       # model_id -> {"js", "thread", "stop", "port"}
_listen_ports = {}  # socket inode -> port


def now_ms():
    return int(time.time() * 1000)


def _fetch_json(url, timeout=2.0):
    """GET a JSON doc from llama-swap. Fresh connection per call, bounded body:
    a hung, restarted, or half-dead upstream can never wedge us."""
    try:
        req = urllib.request.Request(url, headers=_swap_headers({"Accept": "application/json"}))
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read(MAX_BODY))
    except Exception:
        return None


def _fetch_text(url, timeout=1.0):
    """GET a plain body (prometheus text); same bounded, fail-soft contract."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.read(MAX_BODY).decode("utf-8", "replace")
    except Exception:
        return None

# ---- CPU temperature (read from /sys, no subprocess) ----
_cpu_temp_path = None


def find_cpu_temp_path():
    global _cpu_temp_path
    for hwmon in sorted(glob.glob("/sys/class/hwmon/hwmon*")):
        try:
            with open(os.path.join(hwmon, "name")) as f:
                name = f.read().strip()
        except Exception:
            continue
        if name == "k10temp":
            p = os.path.join(hwmon, "temp1_input")
            if os.path.exists(p):
                _cpu_temp_path = p
                return p
    return None


def read_cpu_temp():
    global _cpu_temp_path
    if _cpu_temp_path is None:
        _cpu_temp_path = find_cpu_temp_path()
    if _cpu_temp_path is None:
        return None
    try:
        with open(_cpu_temp_path) as f:
            return int(f.read().strip()) / 1000.0
    except Exception:
        return None


def read_cpu_power():
    """Current CPU package power (W) via the RAPL helper (root, NOPASSWD sudo).

    Subprocess + sudo/pam churn is expensive; the panel consumes /sys every 3s,
    so results are cached for 3s to avoid spawning sudo once per poll.
    """
    now = time.time()
    if now - _cpu_power_cache["at"] < _SYS_CACHE_TTL_S:
        return _cpu_power_cache["val"]
    val = None
    try:
        out = subprocess.run(["sudo", "-n", "/usr/local/bin/cpu-power.sh"],
                             capture_output=True, text=True, timeout=3)
        v = out.stdout.strip()
        val = float(v) if v else None
    except Exception:
        val = None
    _cpu_power_cache["val"] = val
    _cpu_power_cache["at"] = now
    return val



# ---- local GPU / CPU / RAM readers (unchanged; engine-agnostic) ----
_SYS_CACHE_TTL_S = SYS_CACHE_TTL_S
_cpu_power_cache = {"val": None, "at": 0.0}
_nvidia_cache = {"gpus": [], "at": 0.0}



# ---- GPU identity primitives: the PCI slot is the stable key for a card ----
_amd_slots = []   # PCI slot per AMD card, in published GPU list order
_nv_slots = []    # PCI slot per nvidia-smi index, published after the AMD cards
_render_cache = {"map": {}, "at": 0.0}
_kfd_cache = {"slots": [], "at": 0.0}
_RENDER_TTL_S = 10.0
_KFD_TTL_S = 300.0


def _normalize_bus_id(raw):
    """PCI bus id in any spelling to the canonical 0000:bb:dd.f form."""
    parts = (raw or "").strip().lower().split(":")
    if len(parts) != 3 or not parts[0]:
        return None
    parts[0] = parts[0][-4:].zfill(4)
    return ":".join(parts)


def _published_slots():
    """PCI slots in published GPU list order; scans sysfs until the first system poll fills it."""
    with _lock:
        slots = list(_amd_slots) + list(_nv_slots)
    if slots:
        return slots
    out = []
    for dev in sorted(glob.glob("/sys/class/drm/card[0-9]*/device")):
        if not os.path.exists(os.path.join(dev, "gpu_busy_percent")):
            continue
        s = _normalize_bus_id(_pci_slot(dev))
        if s:
            out.append(s)
    with _lock:
        if not _amd_slots and not _nv_slots:
            _amd_slots[:] = out
    return out


def _gpu_index_for_slot(slot):
    """Published-GPU list index owning a PCI slot; None if that card is not published."""
    want = _normalize_bus_id(slot)
    if not want:
        return None
    slots = _published_slots()
    return slots.index(want) if want in slots else None


def _render_slots():
    """render node name -> PCI slot, from /dev/dri/by-path with a /sys fallback."""
    now = time.time()
    if now - _render_cache["at"] < _RENDER_TTL_S:
        return _render_cache["map"]
    m = {}
    for link in glob.glob("/dev/dri/by-path/*-render"):
        pm = re.search(r"pci-([0-9a-f:.]+)-render", os.path.basename(link))
        if pm:
            m[os.path.basename(os.path.realpath(link))] = _normalize_bus_id(pm.group(1))
    if not m:
        for dev in glob.glob("/sys/class/drm/renderD[0-9]*/device"):
            slot = _pci_slot(dev)
            if slot:
                m[os.path.basename(os.path.dirname(dev))] = _normalize_bus_id(slot)
    _render_cache["map"] = m
    _render_cache["at"] = now
    return m


def _render_order_slots():
    """PCI slots in ascending render-node order, which is how Vulkan numbers devices."""
    m = _render_slots()
    return [m[name] for name in sorted(m, key=lambda n: int(n[7:]))]


def _nv_pci_order():
    """PCI slots in nvidia-smi index order, which is what CUDA_VISIBLE_DEVICES indexes."""
    with _lock:
        return list(_nv_slots)


def _kfd_gpu_slots():
    """PCI slots of compute-capable GPUs in ROCm/HIP device order (KFD topology order)."""
    now = time.time()
    if now - _kfd_cache["at"] < _KFD_TTL_S:
        return _kfd_cache["slots"]
    out = []
    for node in sorted(glob.glob("/sys/class/kfd/kfd/topology/nodes/*"),
                       key=lambda p: int(os.path.basename(p))):
        try:
            with open(os.path.join(node, "properties")) as f:
                text = f.read()
        except Exception:
            continue
        simd = re.search(r"^simd_count (\d+)", text, re.M)
        loc = re.search(r"^location_id (\d+)", text, re.M)
        if not simd or not loc or int(simd.group(1)) <= 0:
            continue
        lid = int(loc.group(1))  # packed segment | bus | device | function
        out.append("%04x:%02x:%02x.%d" % ((lid >> 16) & 0xFFFF, (lid >> 8) & 0xFF,
                                          (lid >> 3) & 0x1F, lid & 0x07))
    _kfd_cache["slots"] = out
    _kfd_cache["at"] = now
    return out


def _proc_text(pid, name):
    try:
        with open(f"/proc/{pid}/{name}", "rb") as f:
            return f.read().decode("utf-8", "replace")
    except Exception:
        return ""


def _proc_ppid(pid):
    """Parent pid; comm can contain spaces and parens, so split only after the last ')'."""
    tail = _proc_text(pid, "stat").rsplit(")", 1)[-1].split()
    return tail[1] if len(tail) > 1 and tail[1].isdigit() else None


def _proc_env(pid):
    env = {}
    for chunk in _proc_text(pid, "environ").split("\0"):
        k, sep, v = chunk.partition("=")
        if sep:
            env[k] = v
    return env


def _proc_render_bytes(pid):
    """render node -> bytes the process maps there; buffer residency, not device opening."""
    out = {}
    for line in _proc_text(pid, "maps").splitlines():
        fields = line.split()
        if len(fields) < 6 or "renderD" not in fields[-1]:
            continue
        try:
            lo, hi = fields[0].split("-")
            size = int(hi, 16) - int(lo, 16)
        except Exception:
            continue
        name = fields[-1].rsplit("/", 1)[-1]
        out[name] = out.get(name, 0) + size
    return out


def _proc_open_renders(pid):
    """Distinct DRM render nodes the process holds open."""
    out = set()
    for fd in glob.glob(f"/proc/{pid}/fd/*"):
        try:
            link = os.readlink(fd)
        except Exception:
            continue
        if "renderD" in link:
            out.add(link.rsplit("/", 1)[-1])
    return out


def _api_device_order(api, env):
    """Device enumeration order an index refers to, per engine API."""
    api = (api or "").lower()
    if api in ("cuda", "nv"):
        return _nv_pci_order()
    if api in ("hip", "rocm", "roc", "rocr"):
        return _kfd_gpu_slots()
    if api in ("vk", "vulkan"):
        return _render_order_slots()
    if env.get("HIP_VISIBLE_DEVICES") or env.get("ROCR_VISIBLE_DEVICES"):
        return _kfd_gpu_slots()
    if env.get("CUDA_VISIBLE_DEVICES"):
        return _nv_pci_order()
    return _render_order_slots()


def _slot_for_api_device(token, env):
    """Engine device token ('1', 'HIP1', 'cuda:0', 'vulkan0') -> PCI slot."""
    m = re.fullmatch(r"(?i)(?:(hip|rocm|roc|rocr|cuda|nv|vulkan|vk)??[-_ :]?|)(\d+)",
                     (token or "").strip())
    if not m:
        return None
    order = _api_device_order(m.group(1), env)
    idx = int(m.group(2))
    return order[idx] if 0 <= idx < len(order) else None


def _slot_from_visible_devices(env):
    """First device of a *_VISIBLE_DEVICES restriction -> PCI slot."""
    for key in ("HIP_VISIBLE_DEVICES", "ROCR_VISIBLE_DEVICES", "CUDA_VISIBLE_DEVICES"):
        val = (env.get(key) or "").strip()
        if not val:
            continue
        first = val.split(",")[0].strip()
        if first.isdigit():
            api = "cuda" if key.startswith("CUDA") else "hip"
            order = _api_device_order(api, env)
            idx = int(first)
            if 0 <= idx < len(order):
                return order[idx]
    return None


def _pci_slot(path):
    try:
        real = os.path.realpath(path)
        m = re.findall(r"0000:[0-9a-f]{2}:[0-9a-f]{2}\.[0-9a-f]", real)
        return m[-1] if m else None
    except Exception:
        return None



# ---- GPU alias: short brand+model from PCI subsystem vendor + device ID ----
_SUBSYS_VENDOR_NAMES = {
    0x1458: "Gigabyte", 0x1da2: "Sapphire", 0x1043: "ASUS",
    0x196d: "Club 3D", 0x103c: "HP",
    0x10b5: "MSI", 0x1849: "ASRock", 0x106b: "Leadtek",
    0x107d: "Palit", 0x1462: "PNY", 0x14f6: "Zotac",
}
_DEVICE_SHORT_NAMES = {
    0x7550: "9070", 0x7551: "9070 XT", 0x7400: "9070 XT",
    0x7300: "7900 XTX", 0x744c: "7900 XT", 0x744d: "7900 XT",
    0x6f00: "7900 XTX", 0x6f10: "7900 XT",
}


def _gpu_alias(dev_path):
    """Short alias: Brand Model from PCI subsystem vendor + device ID."""
    try:
        with open(os.path.join(dev_path, "subsystem_vendor")) as f:
            vendor = int(f.read().strip(), 16)
        with open(os.path.join(dev_path, "device")) as f:
            device = int(f.read().strip(), 16)
    except Exception:
        return None
    brand = _SUBSYS_VENDOR_NAMES.get(vendor)
    model = _DEVICE_SHORT_NAMES.get(device)
    if brand and model:
        return brand + " " + model
    if brand:
        return brand + " " + format(device, "#x")
    return None


_gpu_name_map = {}
_gpu_name_map_loaded = False


def _load_gpu_name_map():
    global _gpu_name_map, _gpu_name_map_loaded
    if _gpu_name_map_loaded:
        return
    _gpu_name_map_loaded = True
    try:
        out = subprocess.run(["lspci"], capture_output=True, text=True, timeout=5).stdout
        for line in out.splitlines():
            m = re.match(r"([0-9a-f]{2}:[0-9a-f]{2}\.[0-9a-f])\s+VGA compatible controller.*?:\s+(.+)$", line)
            if not m:
                continue
            slot_short = m.group(1)
            name = m.group(2).strip()
            name = re.sub(r"\s*\[[0-9a-f]{4}:[0-9a-f]{4}\].*$", "", name).strip()
            _gpu_name_map["0000:" + slot_short] = name
    except Exception:
        pass


def _gpu_name(slot, fallback):
    _load_gpu_name_map()
    return _gpu_name_map.get(slot, fallback) if slot else fallback


def _read_sysfs_int(path):
    try:
        with open(path) as f:
            return int(f.read().strip())
    except Exception:
        return None


def _find_rocm_smi():
    import shutil
    p = shutil.which("rocm-smi")
    if p:
        return p
    cands = sorted(glob.glob("/opt/rocm*/bin/rocm-smi"))
    return cands[0] if cands else None


_rocm_smi = _find_rocm_smi()
_amd_gpu_names = None


def _load_amd_gpu_names():
    global _amd_gpu_names
    if _amd_gpu_names is not None:
        return _amd_gpu_names
    names = []
    if _rocm_smi:
        try:
            out = subprocess.run([_rocm_smi, "--showproductname"],
                                 capture_output=True, text=True, timeout=15).stdout
            for line in out.splitlines():
                m = re.search(r"Card Series:\s*(.+)$", line)
                if m:
                    names.append(m.group(1).strip())
        except Exception:
            pass
    _amd_gpu_names = names
    return names


def _find_amdgpu_hwmon_by_slot():
    mapping = {}
    for hwmon in sorted(glob.glob("/sys/class/hwmon/hwmon*")):
        try:
            with open(os.path.join(hwmon, "name")) as f:
                if f.read().strip() != "amdgpu":
                    continue
        except Exception:
            continue
        slot = _pci_slot(os.path.join(hwmon, "device"))
        if slot:
            mapping[slot] = hwmon
    return mapping


def _read_amd_gpus():
    gpus = []
    slots = []
    hwmon_by_slot = _find_amdgpu_hwmon_by_slot()
    for dev in sorted(glob.glob("/sys/class/drm/card[0-9]*/device")):
        busy = os.path.join(dev, "gpu_busy_percent")
        if not os.path.exists(busy):
            continue
        slot = _pci_slot(dev)
        util = _read_sysfs_int(busy) or 0
        vram_total = _read_sysfs_int(os.path.join(dev, "mem_info_vram_total")) or 0
        vram_used = _read_sysfs_int(os.path.join(dev, "mem_info_vram_used")) or 0
        g = {
            "name": _gpu_name(slot, "AMD GPU"),
            "util": float(util),
            "temp": 0.0, "temp_max": None, "temp_hotspot": 0.0,
            "vram_temp": 0.0,
            "vram_used": vram_used,
            "vram_total": vram_total,
            "power": 0.0,
            "fan": 0.0,
            "alias": _gpu_alias(dev),
        }
        hwmon = hwmon_by_slot.get(slot)
        if hwmon:
            def _t(label):
                for tp in sorted(glob.glob(os.path.join(hwmon, "temp*_input"))):
                    lp = os.path.join(os.path.dirname(tp),
                                      os.path.basename(tp).replace("_input", "_label"))
                    try:
                        with open(lp) as f:
                            if f.read().strip().lower() == label:
                                return _read_sysfs_int(tp)
                    except Exception:
                        continue
                return None
            edge = _t("edge"); junction = _t("junction"); mem = _t("mem")
            if edge is not None:
                g["temp"] = edge / 1000.0
            if junction is not None:
                g["temp_max"] = junction / 1000.0
                g["temp_hotspot"] = junction / 1000.0
            if mem is not None:
                g["vram_temp"] = mem / 1000.0
            fan_rpm = _read_sysfs_int(os.path.join(hwmon, "fan1_input"))
            fan_max = _read_sysfs_int(os.path.join(hwmon, "fan1_max"))
            if fan_rpm is not None and fan_max:
                g["fan"] = min(100.0, 100.0 * fan_rpm / fan_max)
            pwr = _read_sysfs_int(os.path.join(hwmon, "power1_average"))
            if pwr is not None:
                g["power"] = pwr / 1e6
        gpus.append(g)
        slots.append(_normalize_bus_id(slot))
    _amd_slots[:] = slots
    amd_names = _load_amd_gpu_names()
    for i, g in enumerate(gpus):
        if i < len(amd_names):
            g["name"] = amd_names[i]
    return gpus


def _read_nvidia_gpus():
    # nvidia-smi spawns NVML each call (heavy); cache for the panel's 3s cadence.
    now = time.time()
    if now - _nvidia_cache["at"] < _SYS_CACHE_TTL_S:
        return _nvidia_cache["gpus"]
    gpus = []
    try:
        out = subprocess.run(
            [NVIDIA_SMI, "--query-gpu=index,name,utilization.gpu,temperature.gpu,"
             "power.draw,memory.used,memory.total,pci.bus_id",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5,
        ).stdout
        bus_ids = []
        for line in out.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 7:
                continue
            def _num(s):
                s = s.strip()
                if s in ("", "[N/A]", "N/A"):
                    return None
                try:
                    return float(s)
                except ValueError:
                    return None
            idx, name = parts[0], parts[1]
            util = _num(parts[2]) or 0.0
            temp = _num(parts[3]) or 0.0
            power = _num(parts[4]) or 0.0
            mem_used = (_num(parts[5]) or 0.0) * 1024 * 1024
            mem_total = (_num(parts[6]) or 0.0) * 1024 * 1024
            gpus.append({
                "name": name, "util": util, "temp": temp, "temp_max": None,
                "vram_temp": 0.0, "vram_used": mem_used, "vram_total": mem_total,
                "power": power, "fan": 0.0,
            })
            bus_ids.append(_normalize_bus_id(parts[7]) if len(parts) > 7 else None)
    except Exception:
        pass
    if gpus:
        _nv_slots[:] = bus_ids
    _nvidia_cache["gpus"] = gpus
    _nvidia_cache["at"] = now
    return gpus


def _read_cpu():
    global _cpu_prev
    try:
        with open("/proc/stat") as f:
            lines = f.read().splitlines()
    except Exception:
        return 0.0, []
    sample = {}
    for line in lines:
        parts = line.split()
        if not parts or not parts[0].startswith("cpu"):
            continue
        vals = [int(x) for x in parts[1:]]
        idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
        sample[parts[0]] = (idle, sum(vals))
    if not sample:
        return 0.0, []
    cores = []
    agg = 0.0
    prev = _cpu_prev
    for name in sorted(sample):
        idle, total = sample[name]
        p = prev.get(name)
        if p is None:
            continue
        d_idle = idle - p[0]; d_total = total - p[1]
        if d_total <= 0:
            continue
        pct = max(0.0, min(100.0, (1.0 - d_idle / d_total) * 100.0))
        if name == "cpu":
            agg = pct
        else:
            cores.append(pct)
    _cpu_prev = sample
    return agg, cores


def _read_ram():
    try:
        with open("/proc/meminfo") as f:
            info = {}
            for line in f:
                k, _, v = line.partition(":")
                info[k.strip()] = int(v.strip().split()[0]) * 1024
        total = info.get("MemTotal", 0)
        avail = info.get("MemAvailable", info.get("MemFree", 0))
        return max(0, total - avail), total
    except Exception:
        return 0, 0


# ====================== BACKEND DISCOVERY + /metrics ======================
# Map socket inode -> listen port (from /proc/net/tcp + tcp6).
_listen_ports = {}


def _refresh_listen_ports():
    """Rebuild inode->listen-port map. Returns dict {port: count} of unique ports."""
    global _listen_ports
    _listen_ports = {}
    for f in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            lines = open(f).read().splitlines()[1:]
        except Exception:
            continue
        for line in lines:
            p = line.split()
            if len(p) < 10 or p[3] != "0A":
                continue
            try:
                inode = int(p[9])
                port = int(p[1].rsplit(":", 1)[-1], 16)
            except Exception:
                continue
            if port > 0:
                _listen_ports[inode] = port
    return dict(_listen_ports)


def _list_listen_ports():
    """All unique LISTEN ports on the box."""
    return sorted({v for v in _listen_ports.values()})


def poll_system():
    # Read outside the lock: subprocess-backed reads (RAPL, nvidia-smi) can
    # take seconds; holding the lock would stall every HTTP/MCP handler.
    now = now_ms()
    try:
        gpus = _read_amd_gpus() + _read_nvidia_gpus()
        any_busy = any(g.get("util", 0) > GPU_BUSY_UTIL for g in gpus)
        cpu_pct, cpu_cores = _read_cpu()
        ram_used, ram_total = _read_ram()
        cpu_temp = read_cpu_temp()
        cpu_power = read_cpu_power()
        with _lock:
            gpu["gpus"] = gpus
            gpu["updated_at"] = now
            for gi, g in enumerate(gpus):
                if g.get("util", 0) > GPU_BUSY_UTIL:
                    s = _session_for(gi)
                    s["temp"].append(g.get("temp", 0.0))
                    if g.get("temp_hotspot") is not None:
                        s["hot"].append(g["temp_hotspot"])
                    if g.get("power", 0) > 0:
                        s["pwr"].append(g["power"])
            if any_busy:
                perf["last_gpu_busy"] = now
            sysinfo["cpu"] = cpu_pct
            sysinfo["cpu_cores"] = cpu_cores
            sysinfo["ram_used"] = ram_used
            sysinfo["ram_total"] = ram_total
            sysinfo["cpu_temp"] = cpu_temp
            sysinfo["cpu_power"] = cpu_power
            sysinfo["updated_at"] = now
    except Exception as e:
        print(f"system poll error: {e}", flush=True)



# ====================== ENGINE LOG PARSERS (per-model) ======================
RE_TG = re.compile(r"tg =\s+([\d.]+) t/s(?:,\s*tg_3s =\s+([\d.]+) t/s)?")
RE_PROMPT = re.compile(r"prompt processing.*?/\s*([\d.]+) tokens per second")
RE_PROMPT_PROGRESS = re.compile(r"progress = ([\d.]+)")
RE_PROMPT_FULL = re.compile(
    r"prompt processing, n_tokens =\s*(\d+), progress = ([\d.]+), t =\s*([\d.]+) s / ([\d.]+) tokens per second")
RE_PROMPT_EVAL = re.compile(r"prompt eval time.*?\(\s*[\d.]+\s+ms per token,\s*([\d.]+)\s+tokens per second\)")
RE_EVAL = re.compile(r"eval time.*?\(\s*[\d.]+\s+ms per token,\s*([\d.]+)\s+tokens per second\)")
RE_DRAFT = re.compile(r"draft acceptance =\s*([\d.]+)")
TG_MAX = 2000     # above this, a tg sample is timing garbage, not a real speed
PP_MAX = 1_000_000
HIST_BINS = 9     # session histogram bins; with the widths below: TG 0..90+, PP 0..900+
RE_STRATA_GEN = re.compile(
    r"\[strata\].*?:\s*([\d,]+)\s+of\s+(?:max\s+([\d,]+)|budget\s+[\d,]+\s*\(max\s+[\d,]+\))"
    r"\s+tokens,\s*([\d.]+)\s+tok/s")
RE_STRATA_PP = re.compile(
    r"\[strata\].*?reading the prompt:\s*([\d,]+)(?:\s+of\s+([\d,]+))?\s+tokens,\s*(?:([\d.]+)\s+tok/s,\s*)?([\d.]+)\s+s")
RE_STRATA_DONE = re.compile(
    r"\[strata\].*?\bdone:\s*([\d,]+)\s+tokens in\s+[\d.,]+\s+s\s*\(([\d.]+)\s+tok/s\)")
RE_STRATA_REQ = re.compile(
    r"\[strata\].*?prefill\s+([\d.]+)\s+tok/s\s+decode\s+([\d.]+)\s+tok/s")
RE_STRATA_SERVE = re.compile(
    r"strata serve: prompt [\d,]+ tokens = [\d,]+ reused \+ (\d[\d,]*) read in ([\d.]+) ms"
    r" \(([\d.]+) tok/s\), (\d[\d,]*) generated in ([\d.]+) ms \(([\d.]+) tok/s\),"
    r" drafts accepted (\d[\d,]*) of (\d[\d,]*)")
# Nemochonk HTTP summary: one line per completed request with pp, tg and MTP acceptance.
RE_NC_HTTP = re.compile(
    r"\[nc-http\]\s+#(\d+)\s+(\S+)\s+pp=(\d+)\s+\(([\d.]+)\s+tok/s\)\s+"
    r"tg=(\d+)\s+\(([\d.]+)\s+tok/s\)\s+hit=([\d.]+)%\s+mtp=([\d.]+)%\s+finish=(\S+)")
_request_log = deque(maxlen=500)
RE_TASK = re.compile(r"\btask\s+(\d+)\b")
RE_LAUNCH = re.compile(r"launch_slot_:.*?\btask\s+(\d+)\b")
RE_RELEASE = re.compile(r"\brelease:.*?\btask\s+(\d+)\b.*?\btruncated\s*=\s*(\d+)")
RE_PROMPT_EVAL_DETAIL = re.compile(
    r"prompt eval time\s*=\s*[\d.]+\s*ms\s*/\s*(\d+)\s*tokens\s*\(.*?([\d.]+)\s+tokens per second\)")
RE_EVAL_DETAIL = re.compile(
    r"(?<!prompt )eval time\s*=\s*[\d.]+\s*ms\s*/\s*(\d+)\s*tokens\s*\(.*?([\d.]+)\s+tokens per second\)")
PP_HISTORY_S = 30.0


def _num(s):
    return float(s.replace(",", ""))


def _compute_pp_eta(history):
    """ETA seconds to finish the prefill from progress samples (n, prog, t)."""
    if len(history) < 2:
        return None
    n_cur, prog, t_cur = history[-1][1], history[-1][2], history[-1][3]
    if prog <= 0.0 or prog >= 1.0:
        return None
    n_total = n_cur / prog
    if n_total <= n_cur + 1:
        return None
    S11 = S12 = S22 = S1t = S2t = 0.0
    for (_, n_i, _, t_i) in history:
        x1 = float(n_i); x2 = 0.5 * n_i * n_i
        S11 += x1 * x1; S12 += x1 * x2; S22 += x2 * x2
        S1t += x1 * t_i; S2t += x2 * t_i
    det = S11 * S22 - S12 * S12
    if abs(det) >= 1e-9:
        a = (S1t * S22 - S2t * S12) / det
        b = (S11 * S2t - S12 * S1t) / det
        if a >= 0 and b >= 0:
            def T(n):
                return a * n + 0.5 * b * n * n
            return round(max(0.0, T(n_total) - T(n_cur)), 1)
    # Linear fallback for near-linear prefills where the quadratic fit is ill-conditioned.
    now_cur, n_prev, now_prev = history[-1][0], history[-2][1], history[-2][0]
    dt = (now_cur - now_prev) / 1000.0
    dn = n_cur - n_prev
    if dt > 0.1 and dn > 0:
        rate = dn / dt
        if rate > 0:
            return round(max(0.0, (n_total - n_cur) / rate), 1)
    return None


def new_model_state():
    return {
        "gen": 0.0, "gen_at": 0, "pp": 0.0, "pp_at": 0,
        "pp_progress": 0.0, "pp_progress_at": 0, "pp_eta": None, "pp_hist": [],
        "gen_final": 0.0, "gen_final_at": 0, "pp_final": 0.0, "pp_final_at": 0,
        "mtp": 0.0, "mtp_valid": False, "mtp_at": 0,
        "tg_seq": 0, "tg_samples": deque(maxlen=500),
        "pp_seq": 0, "pp_samples": deque(maxlen=500),
        "last_activity": 0, "strata_pp_prev": None, "model_id": None,
        "llama_task": None, "llama_tasks": {}, "llama_active": set(),
        "slot_active": False, "slot_phase": "", "slot_task": None,
        "slot_prompt_total": 0, "slot_prompt_done": 0, "slot_decoded": 0,
        "slot_progress": 0.0, "slot_at": 0, "slot_stalled": False,
        "slot_last_change_at": 0, "_slot_prev": None,
    }


def _sample_tg(js, v):
    if not (0 < v <= TG_MAX):  # junk from near-zero timing intervals (can reach 1e5+)
        return
    js["tg_samples"].append(round(v, 2))
    js["tg_seq"] += 1


def _sample_pp(js, v):
    if not (0 < v <= PP_MAX):  # PP legitimately bursts to 1e5 on cache loads; above that is junk
        return
    js["pp_samples"].append(round(v, 2))
    js["pp_seq"] += 1


_LOG_TS_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)\.(\d+)\s")
_CLK_TCK = os.sysconf("SC_CLK_TCK") if hasattr(os, "sysconf") else 100
_boot_ms_cache = None


def _rel_line_ms(text):
    """Line prefix from engine logs: minutes.seconds.milliseconds.microseconds."""
    m = _LOG_TS_RE.match(text or "")
    if not m:
        return None
    minutes, seconds, millis, micros = map(int, m.groups())
    return minutes * 60000 + seconds * 1000 + millis + micros / 1000.0


def _boot_time_ms():
    global _boot_ms_cache
    if _boot_ms_cache is None:
        try:
            with open("/proc/stat") as f:
                for line in f:
                    if line.startswith("btime "):
                        _boot_ms_cache = int(line.split()[1]) * 1000
                        break
        except OSError:
            pass
        if _boot_ms_cache is None:
            _boot_ms_cache = 0
    return _boot_ms_cache


def _proc_start_ms(pid):
    try:
        tail = _proc_text(pid, "stat").rsplit(")", 1)[-1].split()
        start_ticks = int(tail[19])
    except (OSError, ValueError, IndexError):
        return None
    boot = _boot_time_ms()
    if not boot:
        return None
    return boot + start_ticks * 1000.0 / _CLK_TCK


def _entry_engine_start_ms(entry):
    port = entry.get("port")
    pid = None
    with _lock:
        b = _backends.get(port) if port is not None else None
        if b:
            pid = b.get("pid")
    if not pid:
        return entry.get("engine_start_ms")
    if entry.get("engine_pid") != pid:
        start = _proc_start_ms(pid)
        entry["engine_pid"] = pid
        entry["engine_start_ms"] = start
    return entry.get("engine_start_ms")


def _retimestamp_gens(entry):
    """Assign wall-clock times to log generations replayed by llama-swap.

    Relative timestamps restart at 0 when the engine is reloaded; the current
    generation anchors to the backend process start, and older generations are
    shifted back by their last relative timestamp.
    """
    gens = entry.get("gens") or []
    start = _entry_engine_start_ms(entry)
    if not gens or not start:
        return
    now = now_ms()
    uptime = now - start
    anchor = None
    for idx in range(len(gens) - 1, -1, -1):
        if gens[idx].get("max_rel", 0) <= uptime + 300000:
            anchor = idx
            break
    if anchor is None:
        return
    starts = {anchor: start}
    for i in range(anchor - 1, -1, -1):
        starts[i] = starts[i + 1] - gens[i].get("max_rel", 0)
    current_gen = entry.get("gen")
    for i in range(anchor + 1, len(gens)):
        starts[i] = starts[i - 1] + gens[i - 1].get("max_rel", 0)
    for i, gen in enumerate(gens):
        s_ms = starts.get(i)
        if s_ms is None:
            continue
        for rec, rel in gen.get("records", ()):
            rec["ts"] = int(s_ms + rel)


def _prepare_line_time(text, entry, js):
    now = now_ms()
    rel = _rel_line_ms(text)
    if rel is None:
        js["_cur_gen"] = None
        js["_cur_rel_ms"] = None
        return now
    gens = entry.setdefault("gens", [])
    cur = entry.get("gen")
    if cur is None or rel + 2000 < cur.get("max_rel", 0):
        cur = {"max_rel": rel, "records": []}
        gens.append(cur)
        if len(gens) > 24:
            del gens[:-24]
        entry["gen"] = cur
        entry["anchored_start"] = None
    cur["max_rel"] = max(cur.get("max_rel", 0), rel)
    start = _entry_engine_start_ms(entry)
    if start and entry.get("anchored_start") != start:
        entry["anchored_start"] = start
        _retimestamp_gens(entry)
    if cur is entry.get("gen") and len(gens) > 1 and entry.get("anchor_gen") != id(cur):
        # a reset happened: re-anchor previous/current generations
        if start:
            entry["anchor_gen"] = id(cur)
            _retimestamp_gens(entry)
    if start:
        cand = int(start + rel)
        if cand <= now + 5000:
            ts = cand
        else:
            ts = now
    else:
        ts = now
    js["_cur_gen"] = cur
    js["_cur_rel_ms"] = rel
    return ts


def _request_gpu(js):
    mid = js.get("model_id")
    with _lock:
        info = _running.get(mid)
        gpus = list(gpu.get("gpus", []))
    if not info:
        return None
    idx, _ = _model_gpu_info(info.get("port"), info.get("description") or "")
    if idx is not None and 0 <= idx < len(gpus):
        g = gpus[idx]
        return g.get("alias") or g.get("name")
    m = re.search(r"GPU:\s*([^,(]+)", info.get("description") or "")
    return m.group(1).strip() if m else None


def _record_request(rec, js):
    if not rec.get("gpu"):
        name = _request_gpu(js)
        if name:
            rec["gpu"] = name
    gen = js.get("_cur_gen")
    rel = js.get("_cur_rel_ms")
    if gen is not None and rel is not None:
        gen.setdefault("records", []).append((rec, rel))
    with _lock:
        _request_log.append(rec)


def parse_strata(line, js, now=None):
    now = now_ms() if now is None else now
    m = RE_STRATA_SERVE.search(line)
    if m:
        js["pp_final"] = _num(m.group(3)); js["pp_final_at"] = now
        js["gen_final"] = _num(m.group(6)); js["gen_final_at"] = now
        _sample_pp(js, js["pp_final"]); _sample_tg(js, js["gen_final"])
        acc, off = _num(m.group(7)), _num(m.group(8))
        if off > 0:
            js["mtp"] = acc / off * 100.0; js["mtp_valid"] = True; js["mtp_at"] = now
        js["last_activity"] = now
        return
    m = RE_STRATA_PP.search(line)
    if m:
        n_read, n_total = _num(m.group(1)), (_num(m.group(2)) if m.group(2) else 0)
        speed = _num(m.group(3)) if m.group(3) else 0.0
        t_sofar = _num(m.group(4))
        # Delta between progress lines excludes the initial cache-read burst.
        prev = js.get("strata_pp_prev")
        live = speed
        if prev and n_read > prev[0] and t_sofar > prev[1]:
            live = (n_read - prev[0]) / (t_sofar - prev[1])
        js["strata_pp_prev"] = (n_read, t_sofar)
        js["pp"] = live; js["pp_at"] = now; js["last_activity"] = now
        _sample_pp(js, live)
        if n_total > 0:
            js["pp_progress"] = min(1.0, n_read / n_total)
            js["pp_progress_at"] = now
        hist = js["pp_hist"]
        hist.append((now, n_read, min(1.0, n_read / n_total) if n_total > 0 else 0.0, t_sofar))
        cutoff = now - int(PP_HISTORY_S * 1000)
        while hist and hist[0][0] < cutoff:
            hist.pop(0)
        js["pp_eta"] = _compute_pp_eta(hist)
        return
    m = RE_STRATA_REQ.search(line)
    if m:
        js["pp_final"] = _num(m.group(1)); js["pp_final_at"] = now
        js["gen_final"] = _num(m.group(2)); js["gen_final_at"] = now
        _sample_pp(js, js["pp_final"]); _sample_tg(js, js["gen_final"])
        js["last_activity"] = now
        js["strata_pp_prev"] = None
        return
    m = RE_STRATA_DONE.search(line)
    if m:
        js["gen_final"] = _num(m.group(2)); js["gen_final_at"] = now
        _sample_tg(js, js["gen_final"])
        js["last_activity"] = now
        return
    m = RE_STRATA_GEN.search(line)
    if m:
        js["gen"] = _num(m.group(3)); js["gen_at"] = now; js["last_activity"] = now
        _sample_tg(js, js["gen"])
        js["gen_line"] = line[:140]


def parse_nemochonk(line, js, now=None):
    m = RE_NC_HTTP.search(line)
    if not m:
        return
    now = now_ms() if now is None else now
    js["pp"] = _num(m.group(4)); js["pp_at"] = now
    js["pp_final"] = js["pp"]; js["pp_final_at"] = now
    js["gen"] = _num(m.group(6)); js["gen_at"] = now
    js["gen_final"] = js["gen"]; js["gen_final_at"] = now
    js["mtp"] = _num(m.group(8)); js["mtp_valid"] = True; js["mtp_at"] = now
    _sample_pp(js, js["pp"]); _sample_tg(js, js["gen"])
    js["last_activity"] = now
    js["gen_line"] = line[:140]
    rec = {
        "ts": now, "model": js.get("model_id"), "req": int(m.group(1)),
        "kind": m.group(2), "pp_tokens": int(m.group(3)), "pp_tps": _num(m.group(4)),
        "tg_tokens": int(m.group(5)), "tg_tps": _num(m.group(6)),
        "hit": _num(m.group(7)), "mtp": _num(m.group(8)), "finish": m.group(9),
    }
    _record_request(rec, js)


def _llama_task(js, line, now, new=False):
    m = RE_TASK.search(line)
    if not m:
        return None
    tid = int(m.group(1))
    tasks = js.setdefault("llama_tasks", {})
    cur = tasks.get(tid)
    if new or cur is None:
        cur = {
            "task": tid, "ts": now, "last_seen": now,
            "pp_tokens": 0, "pp_tps": 0.0, "tg_tokens": 0, "tg_tps": 0.0,
            "mtp": 0.0, "finish": "stop",
        }
        tasks[tid] = cur
    cur["last_seen"] = now
    js.setdefault("llama_active", set()).add(tid)
    js["llama_task"] = cur
    return cur


def _finish_llama_task(js, line, now=None):
    m = RE_RELEASE.search(line)
    if not m:
        return
    tid = int(m.group(1))
    tasks = js.setdefault("llama_tasks", {})
    cur = tasks.pop(tid, None)
    js.setdefault("llama_active", set()).discard(tid)
    if cur is None:
        return
    cur["finish"] = "truncated" if int(m.group(2)) else "stop"
    rec = {
        "ts": now_ms() if now is None else now, "model": js.get("model_id"), "req": tid, "kind": "slot",
        "pp_tokens": cur.get("pp_tokens", 0), "pp_tps": cur.get("pp_tps", 0.0),
        "tg_tokens": cur.get("tg_tokens", 0), "tg_tps": cur.get("tg_tps", 0.0),
        "hit": None, "mtp": cur.get("mtp", 0.0), "finish": cur["finish"],
    }
    _record_request(rec, js)
    if js.get("llama_task") is cur:
        js["llama_task"] = None


def parse_line(line, js, now=None):
    """Parse one engine log line into this model's state (per-model stream = no cross-talk)."""
    if now is None:
        now = now_ms()
    if "[strata]" in line:
        parse_strata(line, js, now)
        return
    if "[nc-http]" in line:
        parse_nemochonk(line, js, now)
        return
    if "release:" in line:
        _finish_llama_task(js, line, now)
        return
    if "launch_slot_" in line:
        _llama_task(js, line, now, new=True)
        return
    if not any(k in line for k in ("print_timing", "eval time", "tg =",
                                   "draft acceptance", "prompt processing")):
        return
    cur = _llama_task(js, line, now)
    m = RE_TG.search(line)
    if m:
        v = float(m.group(2) if m.group(2) is not None else m.group(1))
        if 0 < v <= TG_MAX:
            js["gen"] = v
            js["gen_at"] = now
            js["gen_line"] = line[:140]
        js["last_activity"] = now
        _sample_tg(js, v)
        return
    if "prompt processing" in line:
        m = RE_PROMPT.search(line)
        if m:
            js["pp"] = float(m.group(1)); js["pp_at"] = now; js["last_activity"] = now
            _sample_pp(js, js["pp"])
            mp = RE_PROMPT_PROGRESS.search(line)
            mf = RE_PROMPT_FULL.search(line)
            if mf:
                prog = float(mf.group(2))
                hist = js["pp_hist"]
                # Progress going backwards = new prefill: drop stale fit points.
                if hist and prog < hist[-1][2] - 0.05:
                    hist.clear()
                hist.append((now, int(mf.group(1)), prog, float(mf.group(3))))
                cutoff = now - int(PP_HISTORY_S * 1000)
                while hist and hist[0][0] < cutoff:
                    hist.pop(0)
                js["pp_progress"] = prog
                js["pp_progress_at"] = now
                js["pp_eta"] = _compute_pp_eta(hist)
            elif mp:
                js["pp_progress"] = float(mp.group(1))
                js["pp_progress_at"] = now
            return
    if "prompt eval time" in line:
        m = RE_PROMPT_EVAL.search(line)
        if m:
            v = float(m.group(1))
            js["pp"] = v; js["pp_at"] = now
            js["pp_final"] = v; js["pp_final_at"] = now
            js["pp_progress"] = 1.0; js["pp_progress_at"] = now; js["pp_eta"] = None
            _sample_pp(js, v)
            js["last_activity"] = now
            js["pp_hist"] = []
            md = RE_PROMPT_EVAL_DETAIL.search(line)
            if md and cur is not None:
                cur["pp_tokens"] = int(md.group(1))
                cur["pp_tps"] = float(md.group(2))
            return
    if "eval time" in line:
        m = RE_EVAL.search(line)
        if m:
            v = float(m.group(1))
            if 0 < v <= TG_MAX:
                js["gen"] = v
                js["gen_at"] = now
                js["gen_line"] = line[:140]
            js["gen_final"] = v; js["gen_final_at"] = now
            _sample_tg(js, v)
            js["last_activity"] = now
            md = RE_EVAL_DETAIL.search(line)
            if md and cur is not None:
                cur["tg_tokens"] = int(md.group(1))
                cur["tg_tps"] = float(md.group(2))
            return
    if "draft acceptance" in line:
        m = RE_DRAFT.search(line)
        if m:
            js["mtp"] = float(m.group(1)) * 100.0
            js["mtp_valid"] = True; js["mtp_at"] = now
            if cur is not None:
                cur["mtp"] = js["mtp"]


# ====================== PER-MODEL LOG STREAM FOLLOWER ======================
def _follow_model(model_id):
    """Tail llama-swap's per-model log stream (history + live) and parse every timing line."""
    while True:
        with _lock:
            entry = _streams.get(model_id)
            if entry is None or entry["stop"].is_set():
                return
            js = entry["js"]
            js["model_id"] = model_id
            entry["conns"] = entry.get("conns", 0) + 1
        # Fresh progress state per connection: history replay must not double-count.
        js["pp_hist"] = []
        js["strata_pp_prev"] = None
        entry.setdefault("seen", set())
        entry.setdefault("seen_q", deque())
        conn = None
        resp = None
        try:
            conn = http.client.HTTPConnection(SWAP_HOST, SWAP_PORT, timeout=10)
            conn.connect()
            # Read timeout set before getresponse: with Connection: close the
            # socket is dropped after the response, so it must be set now.
            conn.sock.settimeout(STREAM_READ_TIMEOUT_S)
            # Connection: close: no keep-alive state to wedge across a model
            # reload; every cycle is a clean reconnect (replay is deduped).
            conn.request("GET", "/logs/stream/" + urllib.parse.quote(model_id),
                         headers=_swap_headers({"Connection": "close"}))
            resp = conn.getresponse()
            if resp.status != 200:
                resp.read(256)
                time.sleep(3)
                continue
            entry["last_data_at"] = now_ms()
            last_data = time.time()
            conn_deadline = last_data + STREAM_FORCE_RECONNECT_S
            entry["conn_started"] = last_data
            while True:
                with _lock:
                    entry = _streams.get(model_id)
                    if entry is None or entry["stop"].is_set():
                        return
                if time.time() >= conn_deadline:
                    break  # hard cycle bounds any wedged-socket stall
                try:
                    line = resp.readline()
                except (socket.timeout, TimeoutError):
                    # A timed-out makefile is unrecoverable; reconnect (replay is deduped).
                    break
                if not line:
                    break
                text = line.decode("utf-8", "replace")
                entry["last_raw"] = text[:120]
                entry["last_data_at"] = now_ms()
                # After a model reload llama-swap keeps old SSE connections alive with
                # heartbeats but feeds them nothing; force a reconnect when data stalls.
                if text.startswith(":") or not text.strip():
                    if time.time() - last_data > 120:
                        break
                    continue
                last_data = time.time()
                # Reconnects replay the log buffer: never re-stamp a line already parsed,
                # otherwise idle models look freshly active forever.
                seen, seen_q = entry["seen"], entry["seen_q"]
                if text in seen:
                    entry["skipped"] = entry.get("skipped", 0) + 1
                    continue
                entry["parsed"] = entry.get("parsed", 0) + 1
                seen.add(text)
                seen_q.append(text)
                while len(seen_q) > 4000:
                    seen.discard(seen_q.popleft())
                try:
                    parse_line(text, js, _prepare_line_time(text, entry, js))
                except Exception as e:
                    print(f"parse error {model_id}: {e}", flush=True)
        except Exception:
            pass
        finally:
            for _c in (resp, conn):
                try:
                    if _c is not None:
                        _c.close()
                except Exception:
                    pass
        time.sleep(2)


# ====================== LLAMA-SWAP MONITOR (source of truth) ======================
def _port_from_proxy(proxy):
    m = re.search(r"://[^/:]+:(\d+)", proxy or "")
    return int(m.group(1)) if m else None


def _respawn_follower(mid, port, e):
    """Start a follower, carrying parse state and line dedupe so restarts
    neither reset session stats nor double-count log replays."""
    js = e["js"] if e is not None else new_model_state()
    entry = {"js": js, "stop": threading.Event(), "port": port, "thread": None}
    if e is not None:
        entry["seen"] = e.get("seen", set())
        entry["seen_q"] = e.get("seen_q", deque())
        for k in ("gens", "gen", "anchored_start", "anchor_gen"):
            if k in e:
                entry[k] = e[k]
    _streams[mid] = entry
    t = threading.Thread(target=_follow_model, args=(mid,), daemon=True)
    entry["thread"] = t
    t.start()


def poll_running():
    """Refresh the set of running models from llama-swap /running and manage followers."""
    data = _fetch_json(f"http://{SWAP_HOST}:{SWAP_PORT}/running", timeout=3.0)
    if not data or "running" not in data:
        return
    running = data.get("running")
    if not isinstance(running, list) or len(running) > 64:
        return  # a broken upstream must not spawn a swarm of followers
    live = {}
    for item in running:
        if not isinstance(item, dict):
            continue
        mid = item.get("model") or item.get("name")
        port = _port_from_proxy(item.get("proxy") or "")
        if not mid or not port:
            continue
        live[str(mid)] = {
            "port": port,
            "state": item.get("state", ""),
            "description": item.get("description", ""),
            "cmd": (item.get("cmd") or "").replace("\n", " "),
            "seen_at": now_ms(),
        }
    with _lock:
        _running.clear()
        _running.update(live)
        gone = [mid for mid in _streams if mid not in live]
        for mid in gone:
            _streams[mid]["stop"].set()
        for mid, info in live.items():
            e = _streams.get(mid)
            if e is not None and not e["stop"].is_set() \
                    and e["thread"] is not None and e["thread"].is_alive():
                continue
            _respawn_follower(mid, info["port"], e)


# ====================== MODEL CONFIG (effective llama-swap launch flags) ======================
_MODEL_PARAM_CACHE = {}
_MODEL_ALIASES = {
    "ctx": ["--ctx-size", "-c", "--max-context"],
    "kv_k": ["-ctk", "--cache-type-k"],
    "kv_v": ["-ctv", "--cache-type-v"],
    "draft_kv_k": ["-ctkd", "--spec-draft-cache-type-k"],
    "draft_kv_v": ["-ctvd", "--spec-draft-cache-type-v"],
    "kv": ["--kv"],
    "kv_resident": ["--kv-resident"],
    "spec": ["--spec-type"],
    "draft_tokens": ["--spec-draft-n-max", "--draft-max"],
    "draft_model": ["--spec-draft-model", "-md", "--model-draft"],
    "draft_ngl": ["--spec-draft-ngl"],
    "mtp_path": ["--mtp"],
    "reasoning_effort": ["--reasoning-effort", "--reasoning", "-rea"],
    "reasoning_budget": ["--reasoning-budget"],
    "temp": ["--temp", "--temperature"],
    "top_k": ["--top-k", "--top_k"],
    "top_p": ["--top-p", "--top_p"],
    "min_p": ["--min-p", "--min_p"],
    "repeat_penalty": ["--repeat-penalty"],
    "batch": ["-b", "--batch-size"],
    "ubatch": ["-ub", "--ubatch-size"],
    "flash_attn": ["-fa", "--flash-attn"],
    "parallel": ["--parallel", "-np"],
    "ngl": ["-ngl", "--n-gpu-layers", "--gpu-layers"],
    "threads": ["--threads", "-t"],
    "device": ["--device", "-dev"],
    "cache_ram": ["--cache-ram"],
    "cache_reuse": ["--cache-reuse"],
    "valinor_auto": ["--valinor-auto"],
    "engine": ["--engine"],
    "config_path": ["--config"],
    "model_file": ["--model", "-m"],
    "mmproj": ["--mmproj"],
    "host": ["--host"],
    "port": ["--port"],
    "expert_cache": ["--expert-cache"],
    "moe_overlap": ["--moe-cache-cpu-overlap"],
}
_MODEL_BOOL_FLAGS = {
    "--jinja": ("jinja", True),
    "--metrics": ("metrics", True),
    "--no-reasoning-preserve": ("reasoning_preserve", False),
    "--reasoning-preserve": ("reasoning_preserve", True),
    "--kv-unified": ("kv_unified", True),
    "--no-mmap": ("mmap", False),
    "--mlock": ("mlock", True),
    "--no-mmproj": ("mmproj_disabled", True),
}


def _numish(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        pass
    try:
        return float(value)
    except (TypeError, ValueError):
        return value


def _model_stem(path):
    base = os.path.basename(str(path or ""))
    base = re.sub(r"\.(gguf|strata|safetensors|json)$", "", base, flags=re.I)
    return re.sub(r"-\d{5}-of-\d{5}$", "", base)


def _parse_model_flags(cmd):
    try:
        argv = shlex.split(cmd or "")
    except ValueError:
        argv = (cmd or "").split()
    lookup = {name.lower(): canon for canon, names in _MODEL_ALIASES.items() for name in names}
    bools = {k.lower(): v for k, v in _MODEL_BOOL_FLAGS.items()}
    raw = {}
    i = 0
    while i < len(argv):
        tok = argv[i]
        name, eq, inline = tok.partition("=")
        lname = name.lower()
        if lname in bools:
            key, val = bools[lname]
            raw[key] = val
            i += 1
            continue
        if lname in lookup and eq:
            raw[lookup[lname]] = inline
            i += 1
            continue
        if lname in lookup and i + 1 < len(argv):
            raw[lookup[lname]] = argv[i + 1]
            i += 2
            continue
        i += 1
    return argv, raw


def model_params_for(info):
    cmd = info.get("cmd") or ""
    desc = info.get("description") or ""
    cache_key = (cmd, desc)
    cached = _MODEL_PARAM_CACHE.get(cache_key)
    if cached is not None:
        return dict(cached)
    argv, raw = _parse_model_flags(cmd)
    config_path = raw.get("config_path")
    if config_path:
        try:
            with open(os.path.expanduser(str(config_path)), encoding="utf-8") as f:
                spec = json.load(f)
            if isinstance(spec, dict) and isinstance(spec.get("args"), list):
                extra = [str(x) for x in spec["args"]]
                _, extra_raw = _parse_model_flags(" ".join(shlex.quote(x) for x in extra))
                for k, v in extra_raw.items():
                    raw.setdefault(k, v)
                if spec.get("exe"):
                    raw.setdefault("engine", os.path.basename(str(spec["exe"])))
        except Exception:
            pass
    engine = str(raw.get("engine") or (os.path.basename(argv[0]) if argv else ""))
    runtime = engine
    m = re.search(r"\b(Valinor|Strata|llama\.cpp|vLLM|SGLang)\s+(v[\w.-]+)", desc, re.I)
    if m:
        runtime = f"{m.group(1)} {m.group(2)}"
    out = {"key": "", "engine": engine, "runtime": runtime}
    for field in ("ctx", "draft_tokens", "reasoning_budget", "temp", "top_k", "top_p",
                  "min_p", "repeat_penalty", "batch", "ubatch", "parallel", "ngl",
                  "threads", "draft_ngl", "kv_resident", "cache_ram", "cache_reuse"):
        if field in raw:
            out[field] = _numish(raw[field])
    if "ctx" not in out:
        m = re.search(r"\bctx\s*([0-9]{3,})", desc, re.I)
        if m:
            out["ctx"] = int(m.group(1))
    kv = [raw.get("kv_k"), raw.get("kv_v")]
    if any(kv):
        out["kv"] = "/".join(str(x or "f16") for x in kv)
    elif raw.get("kv"):
        out["kv"] = str(raw["kv"])
    else:
        m = re.search(r"\b(q\d+_\w+)\s*K\s*/\s*(q\d+_\w+)\s*V", desc, re.I)
        if m:
            out["kv"] = f"{m.group(1)}/{m.group(2)}"
    dkv = [raw.get("draft_kv_k"), raw.get("draft_kv_v")]
    if any(dkv):
        out["draft_kv"] = "/".join(str(x or "f16") for x in dkv)
    spec = raw.get("spec")
    mtp = bool(raw.get("mtp_path")) or str(spec or "").lower() == "draft-mtp"
    if spec:
        out["spec"] = str(spec)
    elif mtp:
        out["spec"] = "mtp"
    if "draft_tokens" not in out:
        m = re.search(r"\bn-max\s*(\d+)", desc, re.I)
        if m:
            out["draft_tokens"] = int(m.group(1))
    if "draft_tokens" in out and re.search(r"n-max\s*\d+\s+adaptive|adaptive[^.]*n-max", desc, re.I):
        out["draft_tokens_adaptive"] = True
    if raw.get("draft_model"):
        out["draft_model"] = _model_stem(raw["draft_model"])
    if raw.get("model_file"):
        out["model_file"] = _model_stem(raw["model_file"])
    if raw.get("mmproj"):
        out["mmproj"] = _model_stem(raw["mmproj"])
    desc_l = desc.lower()
    audio_only = bool(re.search(r"\b(audio|tts|voice|speech)\b", desc_l)) and not re.search(r"\b(vision|image)\b", desc_l)
    if raw.get("mmproj_disabled") or re.search(r"\b(text[- ]only|no vision|without vision|vision[- ]disabled)\b", desc_l):
        vision_enabled = False
    elif re.search(r"\b(vision|multimodal|image[- ]input)\b", desc_l):
        vision_enabled = True
    elif raw.get("mmproj") and not audio_only:
        vision_enabled = True
    else:
        vision_enabled = False
    out["vision_enabled"] = vision_enabled
    if raw.get("reasoning_effort") is not None:
        out["reasoning_effort"] = str(raw["reasoning_effort"])
    if "reasoning_effort" not in out:
        m = re.search(r"reasoning[- ]effort\s+([a-z]+)", desc, re.I)
        if m:
            out["reasoning_effort"] = m.group(1).lower()
    if "reasoning_budget" not in out:
        m = re.search(r"reasoning[- ]budget\s*(\d+)", desc, re.I)
        if m:
            out["reasoning_budget"] = int(m.group(1))
    if "reasoning_preserve" in raw:
        out["reasoning_preserve"] = bool(raw["reasoning_preserve"])
    for field in ("flash_attn", "device", "expert_cache", "moe_overlap", "valinor_auto"):
        if raw.get(field) not in (None, ""):
            out[field] = raw[field]
    for field in ("jinja", "metrics", "kv_unified", "mmap", "mlock"):
        if field in raw:
            out[field] = bool(raw[field])
    out = {k: v for k, v in out.items() if v not in (None, "")}
    _MODEL_PARAM_CACHE[cache_key] = dict(out)
    return out


def build_model_configs():
    with _lock:
        running = dict(_running)
        gpus = list(gpu.get("gpus", []))
        current = perf.get("model")
    models = {}
    for mid, info in running.items():
        params = model_params_for(info)
        params["key"] = mid
        params["state"] = info.get("state")
        params["port"] = info.get("port")
        params["description"] = info.get("description") or ""
        port = info.get("port")
        if port:
            props = _fetch_json(f"http://{SWAP_HOST}:{port}/props", timeout=1.0)
            modalities = props.get("modalities") if isinstance(props, dict) else None
            if isinstance(modalities, dict) and "vision" in modalities:
                params["vision_enabled"] = bool(modalities.get("vision"))
        idx, _ = _model_gpu_info(info.get("port"), info.get("description"))
        params["gpu"] = gpus[idx].get("alias") if idx is not None and idx < len(gpus) else None
        models[mid] = {k: v for k, v in params.items() if v not in (None, "")}
    return {"updated_at": now_ms(), "current": current, "models": models}


# ====================== PORT -> GPU REGISTRY (process-derived) ======================
def _is_backend(cmd, exe):
    if "llama-swap" in cmd:
        return False
    base = os.path.basename(exe or "")
    if base in BACKEND_BASENAMES or "llama-server" in cmd:
        return True
    if "strata" in cmd.lower() and ("serve" in cmd or "--serve" in cmd):
        return True
    if re.search(r"\b(vllm\s+serve|vllm\.server|/vllm|serve.*--vllm)\b", cmd, re.I) or (
            "vllm" in cmd and base not in ("llama-swap", "")):
        return True
    return False


def _family_pids(pid, kids, cap=12):
    """The port owner plus its descendants; wrapper engines hold buffers in a child."""
    out = [pid]
    i = 0
    while i < len(out) and len(out) < cap:
        out.extend(kids.get(out[i], ()))
        i += 1
    return out


def _rank_render_slots(weights):
    """Mapped bytes per render node as (slot, bytes), largest first, published cards only."""
    rmap = _render_slots()
    out = [(slot, n) for name, n in weights.items()
           if (slot := rmap.get(name)) is not None]
    out.sort(key=lambda t: -t[1])
    return out


def _is_cpu_only(pid, cmd, env):
    """True when the backend was explicitly told to stay off the cards.
    The HIP runtime still opens /dev/dri/renderD* at init even for -ngl 0 (a few MB
    of probe buffers on renderD128), so buffer residency alone misattributes CPU runs."""
    if "--device" in cmd:
        return False  # an explicit device choice wins
    if not re.search(r"(?:^|\s)-ngl[ =]0(?:\D|$)", cmd):
        return False  # off the cards only when explicitly asked for zero layers
    for key in ("CUDA_VISIBLE_DEVICES", "HIP_VISIBLE_DEVICES", "ROCR_VISIBLE_DEVICES"):
        if key in env and not (env.get(key) or "").strip():
            return True
    return False


def _resolve_backend_gpu(pid, cmd, kids):
    """Card a backend works on: buffer residency first, then the engine's own device
    choice, then a single open render node. Returns (index, how) with how unknown on a
    genuine multi-card split, where no single card can be claimed."""
    fam = _family_pids(pid, kids)
    env = _proc_env(pid)
    if _is_cpu_only(pid, cmd, env):
        return None, "cpu"
    weights = {}
    for p in fam:
        for name, n in _proc_render_bytes(p).items():
            weights[name] = weights.get(name, 0) + n
    ranked = _rank_render_slots(weights)
    if ranked:
        top_slot, top_n = ranked[0]
        second = ranked[1][1] if len(ranked) > 1 else 0
        if second == 0 or top_n >= 3 * second:
            idx = _gpu_index_for_slot(top_slot)
            if idx is not None:
                return idx, "buffers"
    m_dev = re.search(r"--device[ =](\S+)", cmd)
    if m_dev:
        idx = _gpu_index_for_slot(_slot_for_api_device(m_dev.group(1), env))
        if idx is not None:
            return idx, "device-flag"
    idx = _gpu_index_for_slot(_slot_from_visible_devices(env))
    if idx is not None:
        return idx, "visible-devices"
    opened = set()
    for p in fam:
        opened |= _proc_open_renders(p)
    if len(opened) == 1:
        idx = _gpu_index_for_slot(_render_slots().get(next(iter(opened))))
        if idx is not None:
            return idx, "render-node"
    return None, "unknown"


def discover_registry():
    """Map LISTEN ports -> {pid, gpu} for inference backends; prune dead entries."""
    listen = _refresh_listen_ports()  # inode -> port
    kids = {}
    backends = []
    for pid_s in sorted(os.listdir("/proc")):
        if not pid_s.isdigit():
            continue
        ppid = _proc_ppid(pid_s)
        if ppid:
            kids.setdefault(ppid, []).append(pid_s)
        cmd = _proc_text(pid_s, "cmdline").replace("\0", " ")
        if not cmd:
            continue
        try:
            exe = os.path.realpath(os.path.join("/proc", pid_s, "exe"))
        except Exception:
            exe = None
        if _is_backend(cmd, exe):
            backends.append((pid_s, cmd))
    found = {}
    for pid_s, cmd in backends:
        fd_inodes = set()
        for fd in glob.glob(f"/proc/{pid_s}/fd/*"):
            try:
                link = os.readlink(fd)
            except Exception:
                continue
            m = re.search(r"socket:\[(\d+)\]", link)
            if m:
                fd_inodes.add(int(m.group(1)))
        ports = sorted({listen[ino] for ino in fd_inodes if ino in listen})
        if not ports:
            continue
        gpu_idx, via = _resolve_backend_gpu(pid_s, cmd, kids)
        for port in ports:
            found[port] = {"pid": int(pid_s), "gpu": gpu_idx, "via": via, "cmd": cmd[:120]}
    with _lock:
        _backends.clear()
        _backends.update(found)


def _model_gpu_info(port, description):
    """(GPU list index, how it was decided) for a running model; index None when the
    process evidence is missing and the description names zero or several card brands."""
    with _lock:
        b = _backends.get(port)
        if b and b.get("gpu") is not None:
            return b["gpu"], b.get("via", "process")
        # cpu-only runs stay gpu=None but keep their own lane: never fall through
        # to description matching for them.
        if b and b.get("via") == "cpu":
            return None, "cpu"
    desc = (description or "").lower()
    with _lock:
        gpus = list(gpu.get("gpus", []))
    hits = []
    for i, g in enumerate(gpus):
        alias = (g.get("alias") or "").lower()
        brand = alias.split()[0] if alias else ""
        if brand and brand in desc:
            hits.append(i)
    if len(hits) == 1:
        return hits[0], "description"
    return None, "unresolved"


def _model_gpu(port, description):
    """GPU list index for a running model, or None when attribution is inconclusive."""
    return _model_gpu_info(port, description)[0]


# ====================== STRATA HTTP ENRICHMENT (progress, drafts, request log) ======================
def _strata_request_rec(model_id, r):
    prompt_tokens = int(r.get("prompt_tokens") or 0)
    reused = int(r.get("reused") or 0)
    fresh = max(0, prompt_tokens - reused)
    prompt_ms = float(r.get("prompt_ms") or 0.0)
    pp_tps = round(fresh / (prompt_ms / 1000.0), 1) if fresh > 0 and prompt_ms > 0 else 0.0
    offered = int(r.get("drafts_offered") or 0)
    accepted = int(r.get("drafts_accepted") or 0)
    mtp = round(100.0 * accepted / offered, 1) if offered > 0 else None
    hit = r.get("hit_rate")
    try:
        hit = round(float(hit) * 100.0, 1) if hit is not None else None
    except (TypeError, ValueError):
        hit = None
    tg_tps = r.get("decode_tok_s")
    try:
        tg_tps = round(float(tg_tps), 1) if tg_tps is not None else 0.0
    except (TypeError, ValueError):
        tg_tps = 0.0
    try:
        ts = int(round((float(r.get("time")) + float(r.get("duration_s") or 0.0)) * 1000))
    except (TypeError, ValueError):
        ts = now_ms()
    return {"ts": ts, "model": model_id, "req": str(r.get("id") or ""),
            "kind": "strata", "pp_tokens": fresh, "pp_tps": pp_tps,
            "tg_tokens": int(r.get("output_tokens") or 0), "tg_tps": tg_tps,
            "hit": hit, "mtp": mtp, "finish": str(r.get("finish") or "")}


def _record_strata_request(js, rec):
    rid = str(rec.get("req") or "")
    with _lock:
        seen = js.setdefault("strata_seen_reqs", set())
        if rid and rid in seen:
            return False
        if rid:
            seen.add(rid)
            q = js.setdefault("strata_seen_q", deque())
            q.append(rid)
            while len(q) > 1000:
                seen.discard(q.popleft())
        if not rec.get("gpu"):
            name = _request_gpu(js)
            if name:
                rec["gpu"] = name
        _request_log.append(rec)
        return True


def enrich_strata(js, port):
    data = _fetch_json(f"http://{SWAP_HOST}:{port}/metrics", timeout=1.0)
    if not data:
        return
    now = now_ms()
    live = data.get("live", {}) or {}
    if live.get("state") == "reading":
        p_read = live.get("prompt_read") or 0
        p_total = live.get("prompt_total") or 0
        if p_total > 0:
            js["pp_progress"] = min(1.0, p_read / p_total)
            js["pp_progress_at"] = now
            mean = live.get("prefill_tok_s_mean")
            if mean:
                remaining = max(0, p_total - p_read)
                js["pp_eta"] = round(remaining / float(mean), 1)
    reqs = data.get("requests") or []
    totals = data.get("totals") or {}
    total = totals.get("requests")
    prev_total = js.get("_strata_total_requests")
    if isinstance(total, int) and isinstance(prev_total, int) and total > prev_total \
            and total - prev_total > len(reqs):
        full = _fetch_json(f"http://{SWAP_HOST}:{port}/metrics?requests=all", timeout=1.5)
        if full and full.get("requests"):
            reqs = full["requests"]
    if isinstance(total, int):
        js["_strata_total_requests"] = total
    if reqs:
        r0 = reqs[0]
        off = r0.get("drafts_offered") or 0
        acc = r0.get("drafts_accepted") or 0
        if off > 0 and acc > 0:
            js["mtp"] = acc / off * 100.0
            js["mtp_valid"] = True
            js["mtp_at"] = now
    model_id = js.get("model_id")
    for r in reversed(reqs):
        if isinstance(r, dict) and r.get("id"):
            _record_strata_request(js, _strata_request_rec(model_id, r))


# ====================== ENGINE COUNTERS (live rates without logs) ======================
RE_PROM = re.compile(r"^llamacpp:([a-z_]+)\s+([-\d.eE+]+)$", re.M)
_backend_prev = {}  # model_id -> {"at": ms, "port": port, "<counter>": value}


def _poll_slots(mid, port, js, now):
    """Read /slots so live phase/progress survives sparse engine logs.

    A long prompt or hung kernel may emit no log line for minutes; the slot state still
    tells us whether it is processing a prompt or decoding, and how far it got."""
    data = _fetch_json(f"http://{SWAP_HOST}:{port}/slots", timeout=1.0)
    active = None
    if isinstance(data, list):
        for slot in data:
            if isinstance(slot, dict) and slot.get("is_processing"):
                active = slot
                break
    if active is None:
        if js.get("slot_active"):
            js["slot_active"] = False
            js["slot_phase"] = ""
            js["slot_stalled"] = False
            js["slot_progress"] = 0.0
            js["slot_prompt_total"] = 0
            js["slot_prompt_done"] = 0
            js["slot_decoded"] = 0
            js["slot_task"] = None
            js["_slot_prev"] = None
        return
    task = active.get("id_task")
    total = int(active.get("n_prompt_tokens") or 0)
    done = int(active.get("n_prompt_tokens_processed") or 0)
    next_tok = active.get("next_token") or []
    decoded = 0
    if isinstance(next_tok, list) and next_tok and isinstance(next_tok[0], dict):
        decoded = int(next_tok[0].get("n_decoded") or 0)
    phase = "decode" if decoded > 0 else "prompt"
    prev = js.get("_slot_prev")
    if not isinstance(prev, dict) or prev.get("task") != task or prev.get("phase") != phase:
        prev = None
        js["slot_last_change_at"] = now
    progress = min(1.0, max(0.0, done / total)) if phase == "prompt" and total > 0 else 0.0
    js["slot_active"] = True
    js["slot_phase"] = phase
    js["slot_task"] = task
    js["slot_prompt_total"] = total
    js["slot_prompt_done"] = done
    js["slot_decoded"] = decoded
    js["slot_at"] = now
    js["slot_progress"] = progress
    if phase == "prompt":
        js["pp_progress"] = progress
        js["pp_progress_at"] = now
    else:
        js["pp_progress"] = 0.0
        js["pp_progress_at"] = 0
    if prev is not None:
        dt_ms = now - int(prev.get("at") or now)
        if 200 <= dt_ms <= 10_000:
            dt = dt_ms / 1000.0
            if phase == "prompt":
                delta = done - int(prev.get("done") or 0)
                if delta > 0:
                    js["pp"] = min(PP_MAX, delta / dt)
                    js["pp_at"] = now
                    js["last_activity"] = now
            else:
                delta = decoded - int(prev.get("decoded") or 0)
                if delta > 0:
                    js["gen"] = min(TG_MAX, delta / dt)
                    js["gen_at"] = now
                    js["last_activity"] = now
    if prev is None or done != int(prev.get("done") or 0) or decoded != int(prev.get("decoded") or 0):
        js["slot_last_change_at"] = now
    js["slot_stalled"] = (now - int(js.get("slot_last_change_at") or now)) > SLOT_STALL_MS
    js["_slot_prev"] = {"task": task, "phase": phase, "done": done, "decoded": decoded, "at": now}


def poll_backend_metrics():
    """Live tok/s from per-engine counters and /slots.

    Valinor/llama.cpp logs timing sparsely; /slots supplies active phase, prompt progress
    and decoded-token deltas when log lines stop arriving."""
    now = now_ms()
    with _lock:
        ports = {mid: info["port"] for mid, info in _running.items()
                 if info.get("state") == "ready"}
        streams = {mid: e["js"] for mid, e in _streams.items()}
    for mid, port in ports.items():
        js = streams.get(mid)
        if js is None:
            continue
        text = _fetch_text(f"http://{SWAP_HOST}:{port}/metrics")
        if text and "llamacpp:" in text:
            cur = {k: float(v) for k, v in RE_PROM.findall(text)}
            prev = _backend_prev.get(mid)
            _backend_prev[mid] = dict(cur, at=now, port=port)
            if prev is not None and prev.get("port") == port \
                    and 0.2 <= (now - prev["at"]) / 1000.0 <= 10.0:
                dgen = cur.get("tokens_predicted_total", 0) - prev.get("tokens_predicted_total", 0)
                dgen_s = cur.get("tokens_predicted_seconds_total", 0) - prev.get("tokens_predicted_seconds_total", 0)
                dpp = cur.get("prompt_tokens_total", 0) - prev.get("prompt_tokens_total", 0)
                dpp_s = cur.get("prompt_seconds_total", 0) - prev.get("prompt_seconds_total", 0)
                if dgen > 0 and dgen_s > 0:
                    js["gen"] = min(TG_MAX, dgen / dgen_s)
                    js["gen_at"] = now
                    js["last_activity"] = now
                if dpp > 0 and dpp_s > 0:
                    js["pp"] = min(PP_MAX, dpp / dpp_s)
                    js["pp_at"] = now
                    js["last_activity"] = now
                dacc = cur.get("spec_decode_num_accepted_tokens_total", 0) - prev.get("spec_decode_num_accepted_tokens_total", 0)
                ddraft = cur.get("spec_decode_num_draft_tokens_total", 0) - prev.get("spec_decode_num_draft_tokens_total", 0)
                if ddraft > 0 and dacc > 0:
                    js["mtp"] = min(100.0, dacc / ddraft * 100.0)
                    js["mtp_valid"] = True
                    js["mtp_at"] = now
        else:
            _backend_prev.pop(mid, None)
        _poll_slots(mid, port, js, now)
    for mid in [m for m in _backend_prev if m not in ports]:
        _backend_prev.pop(mid, None)


# ====================== MERGE + PUBLISH ======================
def merge_perf():
    """Publish per-GPU realtime metrics from per-model streams into perf."""
    now = now_ms()
    with _lock:
        running = dict(_running)
        streams = {mid: e["js"] for mid, e in _streams.items()}
        strata_ports = {mid: info["port"] for mid, info in running.items()
                        if "strata" in (info.get("cmd") or "").lower()}
    for mid, port in strata_ports.items():
        js = streams.get(mid)
        if js:
            try:
                enrich_strata(js, port)
            except Exception:
                pass

    by_gpu = {}
    by_gpu_act = {}
    instances = []
    pending = []
    unattributed = []
    best_mid, best_act, best_entry = None, 0, None
    cpu_entries = {}
    for mid, info in running.items():
        js = streams.get(mid)
        if js is None:
            continue
        gpu_idx, gpu_via = _model_gpu_info(info["port"], info.get("description"))
        # One phase at a time unless several slots/requests are active on this
        # model+GPU: with concurrency, PP and TG may legitimately overlap.
        gen_fresh = now - js["gen_at"] < FRESH_RT_MS and js["gen"] > 0
        pp_fresh = now - js["pp_at"] < FRESH_RT_MS and js["pp"] > 0
        concurrent = len(js.get("llama_active") or ()) > 1
        if concurrent:
            gen = round(js["gen"], 2) if gen_fresh else 0.0
            pp = round(js["pp"], 2) if pp_fresh else 0.0
        else:
            gen = round(js["gen"], 2) if gen_fresh else 0.0
            pp = 0.0
            if pp_fresh and (js["pp_at"] > js["gen_at"] or
                             (gen_fresh and now - js["pp_at"] <= PP_FINAL_PULSE_MS)):
                pp = round(js["pp"], 2)
        slot_active = bool(js.get("slot_active")) and now - js.get("slot_at", 0) < 4_000
        slot_phase = js.get("slot_phase", "") if slot_active else ""
        slot_stalled = bool(js.get("slot_stalled")) if slot_active else False
        prog_fresh = (pp > 0 or (slot_active and slot_phase == "prompt")) \
            and now - js["pp_progress_at"] < FRESH_PROGRESS_MS
        finals_ok = now - max(js["gen_final_at"], js["pp_final_at"]) < FRESH_FINAL_MS
        mtp_ok = js["mtp_valid"] and now - js["mtp_at"] < FRESH_MTP_MS
        entry = {
            "active": gen > 0 or pp > 0 or slot_active,
            "slot_active": slot_active,
            "phase": slot_phase,
            "stalled": slot_stalled,
            "concurrent": concurrent,
            "gen": gen, "gen_at": js["gen_at"], "gen_raw": round(js["gen"], 2),
            "pp": pp, "pp_at": js["pp_at"], "pp_raw": round(js["pp"], 2),
            "pp_progress": js["pp_progress"] if prog_fresh else 0.0,
            "pp_progress_at": js["pp_progress_at"] if prog_fresh else 0,
            "pp_eta": js["pp_eta"] if prog_fresh else None,
            "gen_final": round(js["gen_final"], 2) if finals_ok else 0.0,
            "gen_final_at": js["gen_final_at"],
            "pp_final": round(js["pp_final"], 2) if finals_ok else 0.0,
            "pp_final_at": js["pp_final_at"],
            "mtp": round(js["mtp"], 1) if mtp_ok else 0.0,
            "mtp_valid": mtp_ok,
            "tg_seq": js["tg_seq"], "tg_samples": list(js["tg_samples"]),
            "pp_seq": js["pp_seq"], "pp_samples": list(js["pp_samples"]),
            "model": mid,
        }
        instances.append({"port": info["port"], "model": mid,
                          "gen": gen, "pp": pp, "gpu": gpu_idx, "gpu_via": gpu_via})
        # CPU-only runs get their own lane keyed by model id, never a card.
        if gpu_idx is None and gpu_via == "cpu" and info.get("state") == "ready":
            cpu_entries[mid] = entry
        # Prefer ready models for the headline: a stopping model is not serving.
        if info.get("state") == "ready" and js["last_activity"] > best_act:
            best_act, best_mid, best_entry = js["last_activity"], mid, entry
        # Live rates with no card they can be charged to: say so instead of guessing.
        # CPU-only lanes already have their own row and must not also look unattributed.
        if gpu_idx is None and gpu_via != "cpu" and info.get("state") == "ready" and (gen > 0 or pp > 0):
            unattributed.append({"model": mid, "gen": gen, "pp": pp})
        # Only ready models publish per-GPU realtime: a starting/stopping model
        # would otherwise replay its last generation as a live speed during reload.
        if gpu_idx is not None and info.get("state") == "ready":
            if gpu_idx not in by_gpu or js["last_activity"] >= by_gpu_act.get(gpu_idx, 0):
                by_gpu_act[gpu_idx] = js["last_activity"]
                by_gpu[gpu_idx] = entry
        if gpu_idx is not None:
            pending.append((gpu_idx, mid, js))
        elif gpu_via == "cpu":
            pending.append((("cpu", mid), mid, js))

    # Headline is the busiest ready model's own numbers, whatever card it runs on.
    top = best_entry if best_entry is not None else (by_gpu.get(0) or {})
    realtime = {k: v for k, v in top.items() if k != "model"}
    last_act = max([js["last_activity"] for js in streams.values()] or [0])

    with _lock:
        perf["gen"] = top.get("gen", 0.0)
        perf["pp"] = top.get("pp", 0.0)
        perf["source"] = "stream" if running else "none"
        perf["mtp"] = top.get("mtp", 0.0)
        perf["mtp_valid"] = top.get("mtp_valid", False)
        perf["model"] = best_mid
        perf["unattributed"] = unattributed
        perf["last_activity"] = max(last_act, perf.get("last_gpu_busy", 0))
        perf["realtime"] = realtime
        perf["realtime_by_gpu"] = by_gpu
        perf["realtime_by_cpu"] = cpu_entries
        perf["instances"] = instances
        perf["updated_at"] = now
        for gpu_idx, mid, js in pending:
            _push_samples(_session_for(gpu_idx), mid, js)


def perf_snapshot():
    with _lock:
        snap = dict(perf)
    snap["last_activity"] = max(snap.get("last_activity", 0),
                                perf.get("last_gpu_busy", 0))
    return snap


# ====================== WORKERS ======================
def swap_monitor():
    last_run = 0.0
    while True:
        t = time.time()
        if t - last_run >= RUNNING_POLL_S:
            poll_running()
            last_run = t
        try:
            poll_backend_metrics()
        except Exception:
            pass
        merge_perf()
        time.sleep(MERGE_S)


def stream_watchdog():
    """Respawn followers whose threads died; hard reconnect cycles recover wedged ones."""
    while True:
        time.sleep(WATCHDOG_S)
        try:
            with _lock:
                live = dict(_running)
                stale = [mid for mid, e in _streams.items()
                         if mid in live and (e["stop"].is_set() or e["thread"] is None
                                             or not e["thread"].is_alive())]
                for mid in stale:
                    print(f"watchdog: respawning follower {mid}", flush=True)
                    _respawn_follower(mid, live[mid]["port"], _streams[mid])
        except Exception as ex:
            print(f"watchdog error: {ex}", flush=True)


def registry_worker():
    while True:
        try:
            discover_registry()
        except Exception as e:
            print(f"registry error: {e}", flush=True)
        time.sleep(DISCOVER_S)


def system_worker():
    while True:
        poll_system()
        time.sleep(POLL_S)

# ====================== SESSION AGGREGATION (/stats) ======================
_sessions = {}  # gpu_idx -> session aggregates; the server computes, the client renders


def _session_for(gpu_idx):
    s = _sessions.get(gpu_idx)
    if s is None:
        s = _sessions[gpu_idx] = {
            "model": None,
            "tg": deque(maxlen=500), "pp": deque(maxlen=500),
            "temp": deque(maxlen=500), "hot": deque(maxlen=500),
            "pwr": deque(maxlen=500),
            "tg_seq": 0, "pp_seq": 0,
        }
    return s


def _push_samples(sess, mid, js):
    # A model swap starts a fresh stats session on that GPU.
    if sess["model"] != mid:
        sess["model"] = mid
        sess["tg"].clear(); sess["pp"].clear()
        sess["tg_seq"] = 0; sess["pp_seq"] = 0
    n = js["tg_seq"] - sess["tg_seq"]
    if n > 0:
        for v in list(js["tg_samples"])[-n:]:
            sess["tg"].append(v)
        sess["tg_seq"] = js["tg_seq"]
    n = js["pp_seq"] - sess["pp_seq"]
    if n > 0:
        for v in list(js["pp_samples"])[-n:]:
            sess["pp"].append(v)
        sess["pp_seq"] = js["pp_seq"]


def _hist_bins(deq, width, bins):
    counts = [0] * bins
    for v in deq:
        i = int(v // width)
        counts[min(i, bins - 1)] += 1
    return counts


def _gauge_scale(deq):
    # 98th-percentile speed headroom for the TG bar; immune to single outliers.
    if not deq:
        return 1.0
    vals = sorted(deq)
    return round(vals[min(len(vals) - 1, int(len(vals) * 0.98))], 1) or 1.0


def _agg(deq, width):
    n = len(deq)
    if n == 0:
        return {"hist": [0] * HIST_BINS, "hist_w": width, "n": 0, "mu": 0.0, "p95": 0.0}
    vals = sorted(deq)
    return {"hist": _hist_bins(deq, width, HIST_BINS), "hist_w": width, "n": n,
            "mu": round(sum(vals) / n, 1),
            "p95": round(vals[min(n - 1, int(n * 0.95))], 1)}


def _lane_stats(r, s, now):
    """Shared live-rate and aggregate fields for a GPU or CPU lane."""
    gen_at, pp_at = r.get("gen_at", 0), r.get("pp_at", 0)
    gen_disp = r.get("gen", 0.0) if now - gen_at < FRESH_RT_MS else 0.0
    pp_disp = r.get("pp", 0.0) if now - pp_at < FRESH_RT_MS else 0.0
    tg_s = _agg(s["tg"], 10) if s else _agg(deque(), 10)
    pp_s = _agg(s["pp"], 100) if s else _agg(deque(), 100)
    slot_active = bool(r.get("slot_active"))
    phase = r.get("phase", "") if slot_active else ""
    progress = r.get("pp_progress", 0.0) if (
        now - int(r.get("pp_progress_at") or 0) < FRESH_PROGRESS_MS
        or (slot_active and phase == "prompt")) else 0.0
    return {
        "tg": dict(tg_s, display=round(gen_disp, 1),
                   session_max=_gauge_scale(s["tg"]) if s else 1.0),
        "pp": dict(pp_s, display=round(pp_disp, 1),
                   session_max=_gauge_scale(s["pp"]) if s else 1.0,
                   progress=progress, eta_s=r.get("pp_eta")),
        "mtp": r.get("mtp", 0.0), "mtp_valid": r.get("mtp_valid", False),
        "slot_active": slot_active,
        "phase": phase,
        "stalled": bool(r.get("stalled")) if slot_active else False,
    }


def build_stats():
    now = now_ms()
    with _lock:
        gpus = gpu.get("gpus", [])
        rt = perf.get("realtime_by_gpu", {})
        unatt = [dict(e) for e in perf.get("unattributed", [])]
        out = []
        for idx, g in enumerate(gpus):
            r = rt.get(str(idx)) or rt.get(idx) or {}
            s = _sessions.get(idx)
            lane = _lane_stats(r, s, now)
            out.append({
                "gpu": idx, "alias": g.get("alias"), "model": r.get("model"), **lane,
                "temp_mu": round(sum(s["temp"]) / len(s["temp"]), 1) if s and s["temp"] else 0.0,
                "hot_mu": round(sum(s["hot"]) / len(s["hot"]), 1) if s and s["hot"] else 0.0,
                "pwr_mu": round(sum(s["pwr"]) / len(s["pwr"]), 1) if s and s["pwr"] else 0.0,
            })
        cpus = []
        for mid, r in (perf.get("realtime_by_cpu") or {}).items():
            lane = _lane_stats(r, _sessions.get(("cpu", mid)), now)
            cpus.append({"model": mid, **lane})
        return {"updated_at": now, "gpus": out, "unattributed": unatt, "cpus": cpus}

# ====================== MCP ======================
mcp_server = MCPServer(name="llama-metrics", title="llama-metrics",
                       description="Live inference metrics: per-GPU gen/PP tok/s from llama-swap "
                                   "per-model logs, MTP accept %, active model; GPU util/temp/vram/power/fan.")


@mcp_server.tool()
def get_perf() -> str:
    """Return performance metrics as JSON: per-GPU gen tok/s, PP t/s, MTP accept %, active model, per-model instances."""
    return json.dumps(perf_snapshot())


@mcp_server.tool()
def get_gpu() -> str:
    """Return GPU metrics as JSON: per-GPU util %, temp, vram temp, vram used/total, power W, fan % (all detected GPUs)."""
    with _lock:
        return json.dumps(gpu)


@mcp_server.tool()
def get_sys() -> str:
    """Return system stats as JSON: CPU load % (aggregate + per-core), RAM used/total bytes, CPU temp °C."""
    with _lock:
        return json.dumps(sysinfo)


@mcp_server.tool()
def get_inference_stats() -> str:
    """Return per-GPU session aggregates as JSON: TG/PP histogram bins, n/mean/p95, held display values, gauge max, MTP %, mean busy GPU temps."""
    return json.dumps(build_stats())


def run_mcp():
    try:
        mcp_server.run(transport="streamable-http", host="0.0.0.0", port=MCP_PORT,
                       streamable_http_path="/mcp", stateless_http=True)
    except Exception as e:
        print(f"mcp server stopped: {e}", flush=True)


# ====================== HTTP ======================
def _dashboard_path():
    """Locate dashboard.html: env override, config key, installed copy, repo sibling."""
    env = os.environ.get("LLAMA_METRICS_DASHBOARD")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        _CONFIG.get("dashboard_html"),
        os.path.join(here, "dashboard.html"),
        os.path.join(os.path.dirname(os.path.dirname(here)), "llama-metrics-dashboard", "dashboard.html"),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def dashboard_html():
    path = _dashboard_path()
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj):
        self._send(200, json.dumps(obj).encode(), "application/json")

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        try:
            self._route(path)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self.close_connection = True

    do_HEAD = do_GET

    def _route(self, path):
        if path == "/":
            page = dashboard_html()
            if page is None:
                self._send(404, b"dashboard.html not found\n", "text/plain")
            else:
                self._send(200, page.encode(), "text/html; charset=utf-8")
        elif path == "/requests":
            with _lock:
                self._json({"updated_at": now_ms(), "requests": list(_request_log)})
        elif path == "/perf":
            self._json(perf_snapshot())
        elif path == "/gpu":
            with _lock:
                self._json(dict(gpu))
        elif path == "/sys":
            with _lock:
                self._json(dict(sysinfo))
        elif path == "/stats":
            self._json(build_stats())
        elif path == "/model-config":
            self._json(build_model_configs())
        elif path == "/debug":
            with _lock:
                now = now_ms()
                self._json({
                    "running": {mid: {k: v for k, v in info.items() if k != "cmd"}
                               for mid, info in _running.items()},
                    "backends": {str(p): {"gpu": b.get("gpu"), "via": b.get("via"), "pid": b.get("pid")}
                                 for p, b in _backends.items()},
                    "models": {mid: {
                        "gpu": _model_gpu(e["port"], _running.get(mid, {}).get("description", "")),
                        "conns": e.get("conns", 0),
                        "alive": bool(e["thread"] is not None and e["thread"].is_alive()),
                        "conn_age_s": round(time.time() - e.get("conn_started", 0), 1),
                        "last_data_age_ms": now - e.get("last_data_at", 0),
                        "last_raw": e.get("last_raw", ""), "skipped": e.get("skipped", 0), "parsed": e.get("parsed", 0), "seen": len(e.get("seen", ())),
                        "gen": e["js"]["gen"], "gen_age_ms": now - e["js"]["gen_at"],
                        "gen_line": e["js"].get("gen_line", ""),
                        "pp": e["js"]["pp"], "pp_age_ms": now - e["js"]["pp_at"],
                        "gen_final": e["js"]["gen_final"], "pp_final": e["js"]["pp_final"],
                        "mtp": round(e["js"]["mtp"], 1), "mtp_valid": e["js"]["mtp_valid"],
                        "last_activity_age_ms": now - e["js"]["last_activity"],
                    } for mid, e in _streams.items()},
                })
        elif path == "/health":
            self._send(200, b"ok", "text/plain")
        else:
            self._send(404, b"not found\n", "text/plain")

    def log_message(self, fmt, *args):
        pass


def run_http():
    srv = ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), Handler)
    srv.daemon_threads = True
    print(f"llama-metrics HTTP on :{HTTP_PORT} (/, /perf, /gpu, /sys, /stats, /requests, /model-config), MCP on :{MCP_PORT}", flush=True)
    srv.serve_forever()


def _warmup():
    # First reads are expensive (rocm-smi, nvidia-smi, /proc scan); run them
    # off the main thread so the HTTP/MCP servers come up immediately.
    discover_registry()
    poll_system()
    poll_running()
    merge_perf()


def main():
    def _term(signum, frame):
        print(f"llama-metrics: signal {signum}, shutting down", flush=True)
        os._exit(0)  # clean exit code for systemd; daemon threads die with us
    signal.signal(signal.SIGTERM, _term)
    threading.Thread(target=registry_worker, daemon=True).start()
    threading.Thread(target=system_worker, daemon=True).start()
    threading.Thread(target=run_mcp, daemon=True).start()
    threading.Thread(target=_warmup, daemon=True).start()
    threading.Thread(target=swap_monitor, daemon=True).start()
    threading.Thread(target=stream_watchdog, daemon=True).start()
    run_http()


if __name__ == "__main__":
    main()
