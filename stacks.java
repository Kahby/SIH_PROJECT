import java.util.*;
public class stacks{
    public static void ptb(Stack<Integer> s,int data){
        if(s.isEmpty()){
            s.push(data);
            return;
        }
        int top=s.pop();
        ptb(s,data);
        s.push(top);

    }public static String revstr(String str){
        Stack<Character> s=new Stack<>();
        int idx=0;
        while(idx<str.length()){
            s.push(str.charAt(idx));
            idx++;
        }
        StringBuilder ss=new StringBuilder("");
        while(!s.isEmpty()){
            char curr=s.pop();
            ss.append(curr);
        }
        return ss.toString();
    }
    public static void revstack(Stack<Integer> sss){
        if(sss.isEmpty()){
            return;
        }
        int top=sss.pop();
        revstack(sss);
        ptb(sss,top);
    }
    public static void printstack(Stack<Integer> s){
        while(!s.isEmpty()){
            System.out.println(s.pop());
        }

    }
    public static void stockspan(int stock[],int span[]){
        Stack<Integer> s=new Stack<>();
        span[0]=1;
        s.push(0);
        for(int i=1;i<stock.length;i++){
            int currprice=stock[i];
            while(!s.isEmpty() && currprice>stock[s.peek()]){
                s.pop();

            }
            if(s.isEmpty()){
                span[i]=i+1;
            }
            else{
                int prevhigh=s.peek();
                span[i]=i-prevhigh;
            }
            s.push(i);
        }
    }

    public static void NXTGRTR(int arr[]){
        Stack<Integer> s= new Stack<>();
        int nextgrtr[]=new int[arr.length];
        for(int i=arr.length-1;i>=0;i--){
            while(!s.isEmpty() && arr[s.peek()] <= arr[i]){
                s.pop();
            }
            if(s.isEmpty()){
                nextgrtr[i]=-1;
            }
            else{
                nextgrtr[i]=arr[s.peek()];
            }
            s.push(i);
        }
        for(int i=0;i<nextgrtr.length;i++){
            System.out.print(nextgrtr[i]+" ");
        }

    }

    public static boolean isValid(String str){
        Stack<Integer> s= new Stack<>();
        for(int i=0;i<str.length();i++){
            char ch=str.charAt(i);
            if(ch=='('||ch=='{'||ch=='['){
                s.push(ch);
            }
            else{
                if(s.isEmpty()){
                    return false;
                }
                if(s.peek()=='('&& ch==')'||s.peek()=='{'&& ch=='}'||s.peek()=='['&& ch==']'){
                    s.pop();
                }
                else{
                    return false;
                }
            }
        }
        if(s.isEmpty()){
            return true;
        }
        else{
            return false;
        }
    }
    public boolean isDuplicate(String str){
        Stack<Integer> s=new Stack<>();
        for(int i=0;i<str.length;i++){
            char ch=str.charAt(i);
            //closing
            if(ch==")"){
                int count=0;
                while(s.peek()!="("){
                    s.pop();
                    count++;
                }
                if(count<1){
                    return true;//duplicate
                }
                else{
                    s.pop();//opening pair

                }
            }
            else{
                s.push(ch);
            }
        }
        return false;
    }
    public static void maxArea(int arr[]){
        Stack<Integer> s=new Stack<>();
        int nxt[]=new int[arr.length];
        for(int i=arr.length-1;i>=0;i--){
            while(!s.isEmpty() && arr[i]<=arr[s.peek()]){
                s.pop();
            }
            if(s.isEmpty()){
                nxt[i]=arr.length;
            }
            else{
                nxt[i]=arr[s.peek()];
            }
            s.push(i);

        }
        s.clear();
        int nxtSmlrlft[]=new int[arr.length];
        for(int i=0;i<arr.length;i++){
            while(!s.isEmpty() && arr[i]<=arr[s.peek()]){
                s.pop();
            }
            if(s.isEmpty()){
                nxtSmlrlft[i]=-1;
            }
            else{
                nxtSmlrlft[i]=arr[s.peek()];
            }
            s.push(i);
        }
        int maxarea=0;
        for(int i=0;i<arr.length;i++){
            int height=arr[i];
            int width=nxt[i]-nxtSmlrlft[i]-1;
            int currArea=height*width;
            maxarea=Math.max(currArea,maxarea);
        }
        System.out.println(maxarea);

    }

    
            

    
    


    


        
    public static void main(String args[]){
        int arr[]={2,1,5,6,2,3};
        maxArea(arr);
    }
}