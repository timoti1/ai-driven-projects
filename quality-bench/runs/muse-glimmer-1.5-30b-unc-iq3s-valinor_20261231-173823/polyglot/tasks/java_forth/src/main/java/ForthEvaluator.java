import java.util.*;
class ForthEvaluator {
    List<Integer> evaluateProgram(List<String> input) {
        List<Integer> stack=new ArrayList<>(); Map<String,List<String>> defs=new HashMap<>();
        List<String> tokens=new ArrayList<>(); for(String line:input) tokens.addAll(Arrays.asList(line.split("\\s+")));
        int i=0;
        while(i<tokens.size()){
            String tok=tokens.get(i);
            if(tok.equals(":")){ String name=null; List<String> body=new ArrayList<>(); i++; while(i<tokens.size()&&!tokens.get(i).equals(";")){ if(name==null) name=tokens.get(i).toUpperCase(); else body.add(tokens.get(i).toUpperCase()); i++; } defs.put(name,body); }
            else if(defs.containsKey(tok.toUpperCase())){ tokens.remove(i); tokens.addAll(i, defs.get(tok.toUpperCase())); continue; }
            else {
                String up=tok.toUpperCase();
                switch(up){
                    case "DUP": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.get(stack.size()-1)); break;
                    case "DROP": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.remove(stack.size()-1); break;
                    case "SWAP": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int a=stack.remove(stack.size()-1), b=stack.remove(stack.size()-1); stack.add(a); stack.add(b); break;
                    case "OVER": if(stack.size()<2) throw new IllegalStateException("stack underflow"); stack.add(stack.get(stack.size()-2)); break;
                    case "ROT": if(stack.size()<3) throw new IllegalStateException("stack underflow"); int x=stack.remove(stack.size()-3); stack.add(x); break;
                    case "+": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b2=stack.remove(stack.size()-1), a2=stack.remove(stack.size()-1); stack.add(a2+b2); break;
                    case "-": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b3=stack.remove(stack.size()-1), a3=stack.remove(stack.size()-1); stack.add(a3-b3); break;
                    case "*": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b4=stack.remove(stack.size()-1), a4=stack.remove(stack.size()-1); stack.add(a4*b4); break;
                    case "/": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b5=stack.remove(stack.size()-1), a5=stack.remove(stack.size()-1); if(b5==0) throw new IllegalArgumentException("division by zero"); stack.add(a5/b5); break;
                    case "MOD": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b6=stack.remove(stack.size()-1), a6=stack.remove(stack.size()-1); stack.add(a6%b6); break;
                    case "MAX": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b7=stack.remove(stack.size()-1), a7=stack.remove(stack.size()-1); stack.add(Math.max(a7,b7)); break;
                    case "MIN": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b8=stack.remove(stack.size()-1), a8=stack.remove(stack.size()-1); stack.add(Math.min(a8,b8)); break;
                    case "^": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b9=stack.remove(stack.size()-1), a9=stack.remove(stack.size()-1); stack.add((int)Math.pow(a9,b9)); break;
                    case "&": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b10=stack.remove(stack.size()-1), a10=stack.remove(stack.size()-1); stack.add(a10&b10); break;
                    case "|": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b11=stack.remove(stack.size()-1), a11=stack.remove(stack.size()-1); stack.add(a11|b11); break;
                    case "XOR": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b12=stack.remove(stack.size()-1), a12=stack.remove(stack.size()-1); stack.add(a12^b12); break;
                    case ">": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b13=stack.remove(stack.size()-1), a13=stack.remove(stack.size()-1); stack.add(a13>b13?1:0); break;
                    case "<": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b14=stack.remove(stack.size()-1), a14=stack.remove(stack.size()-1); stack.add(a14<b14?1:0); break;
                    case "=": if(stack.size()<2) throw new IllegalStateException("stack underflow"); int b15=stack.remove(stack.size()-1), a15=stack.remove(stack.size()-1); stack.add(a15==b15?1:0); break;
                    case "0<": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)<0?1:0); break;
                    case "0=": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)==0?1:0); break;
                    case "0>": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)>0?1:0); break;
                    case "1+": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)+1); break;
                    case "1-": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)-1); break;
                    case "2*": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)*2); break;
                    case "2/": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)/2); break;
                    case "NEGATE": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(-stack.remove(stack.size()-1)); break;
                    case "ABS": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(Math.abs(stack.remove(stack.size()-1))); break;
                    case "NOT": if(stack.size()<1) throw new IllegalStateException("stack underflow"); stack.add(stack.remove(stack.size()-1)==0?1:0); break;
                    default: try{ stack.add(Integer.parseInt(tok)); } catch(NumberFormatException e){ throw new IllegalArgumentException("invalid token "+tok); }
                }
            }
            i++;
        }
        return stack;
    }
}