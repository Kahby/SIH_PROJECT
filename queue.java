import java.util.Queue;

public class queue {
    // static class Queue{
    //     static int arr[];
    //     static int size;
    //     static int rear;
    //     static int front;
    //     Queue(int n){
    //         arr=new int[n];
    //         size=n;
    //         rear=-1;
    //     }
    //     public static boolean isEmpty(){
    //         return rear==-1 && front==-1;
    //     }
    //     public static boolean isFull(){
    //         return (rear+1)%size==front;
             
    //     }
    //     public static void add(int data){
    //         if(isFull()){
    //             System.out.println("queue is full");
    //             return;
    //         }
    //         if(front==-1){
    //             front=0;  // if front==0 and rear==0 then will it not triggr is full function
    //         }
    //         rear=(rear+1)%size;
    //         arr[rear]=data;
    //     }
    //     public static int remove(){
    //         if(isEmpty()){
    //             return -1;
    //         }


    //         int result=arr[front];
    //         if(rear==front){
    //             rear=front=-1;
    //         }
    //         else{
    //             front=(front+1)%size;
    //         }
            
    //         return result;
    //     }
    // }
    
    // public static class Node{
    //     int data;
    //     Node next;
    //     Node(int data){
    //         this.data=data;
    //         this.next=null;
    //     }
    // }
    // public static class Queue{
    //     static Node head=null;
    //     static Node tail=null;
    //     public static boolean isEmpty(){
    //         return head==null && tail==null;
    //     }
    //     public static void add(int data){
    //         Node newNode=new Node(data);
    //         if(isEmpty()){
    //             head=tail=newNode;
    //             return;
    //         }
    //         tail.next=newNode;
    //         tail=newNode;
    //     }
    //     public static int remove(){
    //         if(isEmpty()){
    //             System.out.println("Queue is empty");
    //             return-1;
    //         }
    //         int front=head.data;
    //         if(head==tail){
    //             head=tail=null;
    //             return front;
                
    //         }
    //         head=head.next;
    //         return front;

    //     }
    //     public static int peek(){
    //         if(isEmpty()){
    //             return -1;
    //         }
    //         return head.data;
    //     }
    // }
    // public static void main(String args[]){
    //     Queue q = new Queue();
    //     q.add(1);
    //     q.add(2);
    //     q.add(3);
    //     while(!q.isEmpty()){
    //         System.out.println(q.peek());
    //         q.remove();
    //     }
    // }

    public static void peintNonrep(String str){
        Queue<Character> q=new LinkedList<>();
        int freq[]=new int[26];
        for(int i=0;i<str.length;i++){
            char ch=str.charAt(i);
            q.add(ch);
            while(!q.isEmpty() && freq[q.peek()-'a']>1){
                q.remove();
            }
            if(q.isEmpty()){
                System.out.print(-1+" ");
            }
            else{
                System.out.println(q.peek()+" ");
            }
        }
    }
    public static void main(String args[]){
        
    }
    
    
}
