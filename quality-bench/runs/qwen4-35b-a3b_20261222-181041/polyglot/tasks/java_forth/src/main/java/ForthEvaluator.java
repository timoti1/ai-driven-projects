import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

class ForthEvaluator {

    private final Map<String, List<String>> definitions = new HashMap<>();
    private final Deque<Integer> stack = new ArrayDeque<>();

    List<Integer> evaluateProgram(List<String> input) {
        for (String line : input) {
            evaluateLine(line);
        }
        List<Integer> result = new ArrayList<>(stack);
        java.util.Collections.reverse(result);
        return result;
    }

    private void evaluateLine(String line) {
        List<String> tokens = tokenize(line);
        int i = 0;
        while (i < tokens.size()) {
            String token = tokens.get(i);
            String upper = token.toUpperCase();
            if (upper.equals(":")) {
                // Definition: : name body ;
                String name = tokens.get(i + 1).toUpperCase();
                List<String> body = new ArrayList<>();
                int j = i + 2;
                while (j < tokens.size() && !tokens.get(j).equals(";")) {
                    body.add(tokens.get(j));
                    j++;
                }
                if (j >= tokens.size()) {
                    throw new IllegalArgumentException("Missing ';' in definition.");
                }
                definitions.put(name, body);
                i = j + 1;
                continue;
            }
            execute(token, upper);
            i++;
        }
    }

    private void execute(String token, String upper) {
        if (isNumber(token)) {
            stack.push(Integer.parseInt(token));
            return;
        }
        switch (upper) {
            case "+" -> {
                int b = pop();
                int a = pop();
                stack.push(a + b);
            }
            case "-" -> {
                int b = pop();
                int a = pop();
                stack.push(a - b);
            }
            case "*" -> {
                int b = pop();
                int a = pop();
                stack.push(a * b);
            }
            case "/" -> {
                int b = pop();
                int a = pop();
                if (b == 0) {
                    throw new IllegalArgumentException("Division by zero.");
                }
                stack.push(a / b);
            }
            case "DUP" -> {
                int a = pop();
                stack.push(a);
                stack.push(a);
            }
            case "DROP" -> pop();
            case "SWAP" -> {
                int b = pop();
                int a = pop();
                stack.push(b);
                stack.push(a);
            }
            case "OVER" -> {
                int b = pop();
                int a = pop();
                stack.push(a);
                stack.push(b);
                stack.push(a);
            }
            default -> {
                List<String> body = definitions.get(upper);
                if (body == null) {
                    throw new IllegalArgumentException("Undefined operation: " + token);
                }
                for (String word : body) {
                    execute(word, word.toUpperCase());
                }
            }
        }
    }

    private int pop() {
        if (stack.isEmpty()) {
            throw new IllegalArgumentException("Stack underflow.");
        }
        return stack.pop();
    }

    private boolean isNumber(String token) {
        if (token.isEmpty()) return false;
        int start = 0;
        if (token.charAt(0) == '-') {
            if (token.length() == 1) return false;
            start = 1;
        }
        for (int i = start; i < token.length(); i++) {
            if (!Character.isDigit(token.charAt(i))) return false;
        }
        return true;
    }

    private List<String> tokenize(String line) {
        List<String> tokens = new ArrayList<>();
        int i = 0;
        while (i < line.length()) {
            char c = line.charAt(i);
            if (Character.isWhitespace(c)) {
                i++;
                continue;
            }
            int start = i;
            while (i < line.length() && !Character.isWhitespace(line.charAt(i))) {
                i++;
            }
            tokens.add(line.substring(start, i));
        }
        return tokens;
    }
}