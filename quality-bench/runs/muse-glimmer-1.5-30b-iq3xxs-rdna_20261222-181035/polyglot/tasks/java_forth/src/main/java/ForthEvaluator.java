
import java.util.*;
class ForthEvaluator {
    List<Integer> evaluateProgram(List<String> input){
        Deque<Integer> stack=new ArrayDeque<>(); Map<String,List<String>> defs=new HashMap<>();
        java.util.List<String> tokens=new ArrayList<>(); for(String s: input) tokens.addAll(Arrays.asList(s.split("\\s+")));
        int idx=0;
        while(idx<tokens.size()){
            if(tokens.get(idx).equals(":")){
                String name=tokens.get(idx+1).toUpperCase(); java.util.List<String> body=new ArrayList<>(); int j=idx+2;
                while(j<tokens.size() && !tokens.get(j).equals(";")){ body.add(tokens.get(j)); j++; }
                defs.put(name, body); idx=j+1;
            } else {
                exec(new ArrayList<>(List.of(tokens.get(idx))), stack, defs);
                idx++;
            }
        }
        return new ArrayList<>(stack);
    }
    void exec(List<String> toks, Deque<Integer> stack, Map<String,List<String>> defs){
        for(String tok: toks){
            String up=tok.toUpperCase();
            try{ stack.push(Integer.parseInt(tok)); }
            catch(NumberFormatException e){
                switch(up){
                    case "+": if(stack.size()<2) throw new StackUnderflowException("Insufficient number of items in stack"); int b=stack.pop(), a=stack.pop(); stack.push(a+b); break;
                    case "-": if(stack.size()<2) throw new StackUnderflowException("Insufficient number of items in stack"); b=stack.pop(); a=stack.pop(); stack.push(a-b); break;
                    case "*": if(stack.size()<2) throw new StackUnderflowException("Insufficient number of items in stack"); b=stack.pop(); a=stack.pop(); stack.push(a*b); break;
                    case "/": if(stack.size()<2) throw new StackUnderflowException("Insufficient number of items in stack"); b=stack.pop(); a=stack.pop(); if(b==0) throw new ArithmeticException("divide by zero"); stack.push(a/b); break;
                    case "DUP": if(stack.isEmpty()) throw new StackUnderflowException("Insufficient number of items in stack"); stack.push(stack.peek()); break;
                    case "DROP": if(stack.isEmpty()) throw new StackUnderflowException("Insufficient number of items in stack"); stack.pop(); break;
                    case "SWAP": if(stack.size()<2) throw new StackUnderflowException("Insufficient number of items in stack"); int x=stack.pop(), y=stack.pop(); stack.push(x); stack.push(y); break;
                    case "OVER": if(stack.size()<2) throw new StackUnderflowException("Insufficient number of items in stack"); java.util.List<Integer> l=new ArrayList<>(stack); stack.push(l.get(1)); break;
                    default: if(defs.containsKey(up)) exec(defs.get(up), stack, defs); else throw new IllegalArgumentException("undefined operation");
                }
            }
        }
    }
    static class StackUnderflowException extends RuntimeException { StackUnderflowException(String m){ super(m);} }
}
