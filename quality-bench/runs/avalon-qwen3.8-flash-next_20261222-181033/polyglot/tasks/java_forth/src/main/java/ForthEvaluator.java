import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

class ForthEvaluator {

    private final Map<String, List<String>> words = new HashMap<>();

    List<Integer> evaluateProgram(List<String> input) {
        List<Integer> stack = new ArrayList<>();
        List<String> tokens = new ArrayList<>();
        for (String line : input) {
            for (String token : line.trim().split("\\s+")) {
                if (!token.isEmpty()) {
                    tokens.add(token);
                }
            }
        }

        int index = 0;
        while (index < tokens.size()) {
            String token = tokens.get(index);
            if (token.equals(":")) {
                if (index + 1 >= tokens.size()) {
                    throw new ForthException("Attempted to define a word without a name");
                }
                String name = tokens.get(index + 1);
                if (isNumber(name)) {
                    throw new ForthException("Attempted to write a non-number as first word");
                }
                List<String> body = new ArrayList<>();
                int cursor = index + 2;
                while (cursor < tokens.size() && !tokens.get(cursor).equals(";")) {
                    String word = tokens.get(cursor).toLowerCase();
                    if (words.containsKey(word)) {
                        body.addAll(words.get(word));
                    } else {
                        body.add(word);
                    }
                    cursor += 1;
                }
                if (cursor >= tokens.size()) {
                    throw new ForthException("Attempted to define a word without a terminator");
                }
                if (body.isEmpty()) {
                    throw new ForthException("Attempted to define a word without a definition");
                }
                words.put(name.toLowerCase(), body);
                index = cursor + 1;
                continue;
            }
            execute(tokens.get(index).toLowerCase(), stack);
            index += 1;
        }
        return stack;
    }

    private static boolean isNumber(String token) {
        return token.matches("-?\\d+");
    }

    private void execute(String token, List<Integer> stack) {
        if (words.containsKey(token)) {
            for (String word : words.get(token)) {
                execute(word, stack);
            }
            return;
        }
        if (isNumber(token)) {
            stack.add(Integer.parseInt(token));
            return;
        }
        switch (token) {
            case "+":
            case "-":
            case "*":
            case "/":
                arithmetic(token, stack);
                return;
            case "dup":
                if (stack.isEmpty()) {
                    throw new ForthException("Stack must have at least 1 item to perform dup");
                }
                stack.add(stack.get(stack.size() - 1));
                return;
            case "drop":
                if (stack.isEmpty()) {
                    throw new ForthException("Stack must have at least 1 item to perform drop");
                }
                stack.remove(stack.size() - 1);
                return;
            case "swap":
                if (stack.size() < 2) {
                    throw new ForthException("Stack must have at least 2 items to perform swap");
                }
                {
                    int top = stack.remove(stack.size() - 1);
                    int below = stack.remove(stack.size() - 1);
                    stack.add(top);
                    stack.add(below);
                }
                return;
            case "over":
                if (stack.size() < 2) {
                    throw new ForthException("Stack must have at least 2 items to perform over");
                }
                stack.add(stack.get(stack.size() - 2));
                return;
            default:
                throw new ForthException("Attempted to use undefined word: " + token);
        }
    }

    private void arithmetic(String operator, List<Integer> stack) {
        if (stack.size() < 2) {
            throw new ForthException(
                "Stack must have at least 2 items to perform arithmetic operations");
        }
        int right = stack.remove(stack.size() - 1);
        int left = stack.remove(stack.size() - 1);
        int result;
        switch (operator) {
            case "+":
                result = left + right;
                break;
            case "-":
                result = left - right;
                break;
            case "*":
                result = left * right;
                break;
            default:
                if (right == 0) {
                    throw new ForthException("Attempted to divide by zero");
                }
                result = left / right;
                break;
        }
        stack.add(result);
    }
}
