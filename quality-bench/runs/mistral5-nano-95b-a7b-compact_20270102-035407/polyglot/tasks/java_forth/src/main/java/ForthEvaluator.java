import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

class ForthEvaluator {
    List<Integer> evaluateProgram(List<String> input) {
        List<Integer> stack = new ArrayList<>();
        Map<String, List<String>> words = new HashMap<>();
        List<String> tokens = new ArrayList<>();
        for (String part : input) for (String token : part.trim().split("\\s+")) if (!token.isEmpty()) tokens.add(token);
        return execute(tokens, stack, words);
    }

    private void require(List<Integer> stack, int count) {
        if (stack.size() < count) throw new IllegalStateException("stack underflow");
    }

    private List<Integer> execute(List<String> tokens, List<Integer> stack, Map<String, List<String>> words) {
        int i = 0;
        while (i < tokens.size()) {
            String token = tokens.get(i);
            String upper = token.toUpperCase();
            if (upper.equals(":")) {
                int end = -1;
                for (int j = i + 1; j < tokens.size(); j++) if (tokens.get(j).equals(";")) { end = j; break; }
                if (end < 0 || end <= i + 2) throw new IllegalArgumentException("invalid definition");
                words.put(tokens.get(i + 1).toUpperCase(), new ArrayList<>(tokens.subList(i + 2, end)));
                i = end + 1;
                continue;
            }
            if (token.equals(";")) throw new IllegalArgumentException("unexpected semicolon");
            if (token.matches("[+-]?\\d+")) {
                stack.add(Integer.valueOf(token));
            } else if (words.containsKey(upper)) {
                execute(words.get(upper), stack, words);
            } else if (upper.equals("+") || upper.equals("-") || upper.equals("*") || upper.equals("/")) {
                require(stack, 2);
                int right = stack.remove(stack.size() - 1), left = stack.remove(stack.size() - 1);
                if (upper.equals("+")) stack.add(left + right);
                else if (upper.equals("-")) stack.add(left - right);
                else if (upper.equals("*")) stack.add(left * right);
                else {
                    if (right == 0) throw new ArithmeticException("divide by zero");
                    stack.add(left / right);
                }
            } else if (upper.equals("DUP")) {
                require(stack, 1); stack.add(stack.get(stack.size() - 1));
            } else if (upper.equals("DROP")) {
                require(stack, 1); stack.remove(stack.size() - 1);
            } else if (upper.equals("SWAP")) {
                require(stack, 2); int a = stack.remove(stack.size() - 1), b = stack.remove(stack.size() - 1); stack.add(a); stack.add(b);
            } else if (upper.equals("OVER")) {
                require(stack, 2); stack.add(stack.get(stack.size() - 2));
            } else throw new IllegalArgumentException("undefined operation: " + token);
            i++;
        }
        return stack;
    }
}
