import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

class ForthEvaluator {
    private final Map<String, List<String>> definitions = new HashMap<>();

    List<Integer> evaluateProgram(List<String> input) {
        final List<String> tokens = new ArrayList<>();
        if (input != null) {
            for (final String line : input) {
                if (line == null || line.isBlank()) continue;
                for (final String token : line.trim().split("\\s+")) tokens.add(token);
            }
        }
        final List<Integer> stack = new ArrayList<>();
        execute(tokens, stack, new HashSet<>());
        return new ArrayList<>(stack);
    }

    private void execute(List<String> tokens, List<Integer> stack, Set<String> expanding) {
        int index = 0;
        while (index < tokens.size()) {
            final String original = tokens.get(index);
            final String token = original.toLowerCase();
            if (token.equals(":")) {
                if (index + 2 >= tokens.size()) throw new IllegalArgumentException("Incomplete word definition");
                final String name = tokens.get(index + 1).toLowerCase();
                if (name.matches("[+-]?\\d+")) throw new IllegalArgumentException("A word definition needs a name");
                final List<String> body = new ArrayList<>();
                index += 2;
                boolean terminated = false;
                while (index < tokens.size()) {
                    if (tokens.get(index).equals(";")) {
                        terminated = true;
                        index++;
                        break;
                    }
                    body.add(tokens.get(index++));
                }
                if (!terminated) throw new IllegalArgumentException("Definition is missing a semicolon");
                definitions.put(name, body);
                continue;
            }
            if (token.equals(";")) throw new IllegalArgumentException("Unexpected semicolon");
            if (isNumber(token)) {
                try {
                    stack.add(Integer.parseInt(token));
                } catch (NumberFormatException exception) {
                    throw new IllegalArgumentException("Integer is out of range: " + original);
                }
                index++;
                continue;
            }
            if (definitions.containsKey(token)) {
                if (!expanding.add(token)) throw new IllegalStateException("Recursive word definition: " + token);
                execute(definitions.get(token), stack, expanding);
                expanding.remove(token);
                index++;
                continue;
            }
            switch (token) {
                case "+":
                    binary(stack, (a, b) -> a + b);
                    break;
                case "-":
                    binary(stack, (a, b) -> a - b);
                    break;
                case "*":
                    binary(stack, (a, b) -> a * b);
                    break;
                case "/":
                    require(stack, 2);
                    if (stack.get(stack.size() - 1) == 0) throw new ArithmeticException("Division by zero");
                    binary(stack, (a, b) -> a / b);
                    break;
                case "dup":
                    if (stack.isEmpty()) throw new IllegalStateException("Stack underflow");
                    stack.add(stack.get(stack.size() - 1));
                    break;
                case "drop":
                    if (stack.isEmpty()) throw new IllegalStateException("Stack underflow");
                    stack.remove(stack.size() - 1);
                    break;
                case "swap":
                    require(stack, 2);
                    final int top = stack.get(stack.size() - 1);
                    stack.set(stack.size() - 1, stack.get(stack.size() - 2));
                    stack.set(stack.size() - 2, top);
                    break;
                case "over":
                    require(stack, 2);
                    stack.add(stack.get(stack.size() - 2));
                    break;
                default:
                    throw new IllegalArgumentException("Unknown word: " + original);
            }
            index++;
        }
    }

    private boolean isNumber(String token) {
        return token.matches("[+-]?\\d+");
    }

    private void require(List<Integer> stack, int count) {
        if (stack.size() < count) throw new IllegalStateException("Stack underflow");
    }

    private void binary(List<Integer> stack, IntBinary operation) {
        require(stack, 2);
        final int left = stack.get(stack.size() - 2);
        final int right = stack.get(stack.size() - 1);
        stack.remove(stack.size() - 1);
        stack.set(stack.size() - 1, operation.apply(left, right));
    }

    @FunctionalInterface
    private interface IntBinary {
        int apply(int left, int right);
    }
}
