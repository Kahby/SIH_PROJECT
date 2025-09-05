// // import java.util.*;

// // public class HashMapCode {
// //     static class HashMap<K, V> {
// //         private class Node {
// //             K key;
// //             V value;

// //             public Node(K key, V value) {
// //                 this.value = value;
// //                 this.key = key;
// //             }
// //         }

// //         private int n; // Number of nodes
// //         private int N; // Number of buckets

// //         @SuppressWarnings("unchecked")
// //         private LinkedList<Node> buckets[];

// //         @SuppressWarnings("unchecked")
// //         public HashMap() {
// //             this.N = 4;
// //             this.buckets = new LinkedList[4];
// //             for (int i = 0; i < 4; i++) {
// //                 this.buckets[i] = new LinkedList<>();
// //             }
// //         }

// //         private int hashFunction(K key) {
// //             int hc = key.hashCode();
// //             return Math.abs(hc) % N; // Use N instead of buckets.length for clarity
// //         }

// //         private int searchInLL(K key, int bi) {
// //             LinkedList<Node> ll = buckets[bi];
// //             int di = 0; // data index
// //             for (int i = 0; i < ll.size(); i++) {
// //                 Node node = ll.get(i); // FIX: Added '='
// //                 if (node.key.equals(key)) { // FIX: Used .equals() for comparison
// //                     return di;
// //                 }
// //                 di++;
// //             }
// //             return -1;
// //         }

// //         @SuppressWarnings("unchecked")
// //         private void rehash() {
// //             LinkedList<Node> oldBuck[] = buckets;
// //             buckets = new LinkedList[N * 2];
// //             N = 2 * N;
// //             for (int i = 0; i < buckets.length; i++) {
// //                 buckets[i] = new LinkedList<>();
// //             }

// //             // Move nodes from old buckets to new buckets
// //             for (int i = 0; i < oldBuck.length; i++) {
// //                 LinkedList<Node> ll = oldBuck[i];
// //                 // FIX: Used a while loop to correctly iterate and remove
// //                 while (!ll.isEmpty()) {
// //                     Node node = ll.remove();
// //                     put(node.key, node.value);
// //                 }
// //             }
// //         }

// //         public void put(K key, V value) {
// //             int bi = hashFunction(key);
// //             int di = searchInLL(key, bi); // di = data index in LL

// //             if (di != -1) { // Key already exists
// //                 Node node = buckets[bi].get(di);
// //                 node.value = value;
// //             } else { // Key doesn't exist
// //                 buckets[bi].add(new Node(key, value));
// //                 n++;
// //             }

// //             double lambda = (double) n / N;
// //             if (lambda > 2.0) {
// //                 rehash();
// //             }
// //         }
        

// //         // It's good practice to also implement other methods like get, containsKey, remove, etc.
// //     }

// //     public static void main(String args[]) {
// //         HashMap<String, Integer> hm = new HashMap<>();
// //         hm.put("India", 100);
// //         hm.put("China", 150); // Corrected the key to "China"
// //         hm.put("US", 50);
// //         hm.put("UK", 75);
// //         hm.put("Canada", 80); // This should trigger a rehash
        
// //         // To verify it works, you would need a get method.
// //         // For example: System.out.println(hm.get("India"));
// //     }
// // }//do implementation of it later
// import java.util.*;
// public class HashMapCode{
//     public static void main(String args[]){
//         // int arr[]={15,-2,2,-8,1,7,10,23};
//         // HashMap<Integer,Integer> hm=new HashMap<>();
//         // int sum=0;
//         // int len=0;
//         // for(int j=0;j<arr.length;j++){
//         //     sum+=arr[j];
//         //     if(hm.containsKey(sum)){
//         //         len=Math.max(len,j-hm.get(sum));
//         //     }
//         //     else{
//         //         hm.put(sum,j);
//         //     }
//         // }
//         // System.out.print("Largest Subarray sum is:"+len);
//         int arr[]={10,2,-2,-20,10};
//         int k=-10;
//         HashMap<Integer,Integer> hm=new HashMap<>();
//         hm.put(0,1);
//         int sum=0;
//         int ans=0;
//         for(int j=0;j<arr.length;j++){
//             sum+=arr[j];
//             if(hm.containsKey(sum-k)){
//                 ans+=hm.get(sum-k);
//             }
//             hm.put(sum,hm.getOrDefault(sum,0)+1);
//         }
//         System.out.println(ans);
//     }
// }
class LRUCache {
    class Node{
        int key;
        int val;
        Node prev;
        Node next;
        Node(int key,int val){
            this.key=key;
            this.val=val;
        }
    }
    public void deleteNode(Node node){
        Node prevv=node.prev;
        Node nexxt=node.next;
        prevv.next=nexxt;
        nexxt.prev=prevv;
    }
    public void addNode(Node node){
        node.next=head.next;
        if (head.next != null) {
            head.next.prev = node;
        }
        head.next=node;
        node.prev=head;
    }
    Node head=new Node(-1,-1);
    Node tail=new Node(-1,-1);
    HashMap<Integer,Node> hm=new HashMap<>();
    int cap;
    public LRUCache(int capacity) {
        cap=capacity;
        head.next=tail;
        tail.prev=head;
    }
    
    public int get(int key) {
        if(hm.containsKey(key)){
            Node node=hm.get(key);
            int ans=node.val;
            System.out.print(node.key);
            hm.remove(key);
            deleteNode(node);
            addNode(node);
            hm.put(key,head.next);
            return ans;
        }
        return -1;
    }

    
    public void put(int key, int value) {
        if (hm.containsKey(key)) {
            Node curr = hm.get(key);
            hm.remove(key);
            deleteNode(curr);
        }

        if (hm.size() == cap) {
            hm.remove(tail.prev.key);
            deleteNode(tail.prev);
        }

        addNode(new Node(key, value));
        hm.put(key, head.next);
    }
}

/**
 * Your LRUCache object will be instantiated and called as such:
 * LRUCache obj = new LRUCache(capacity);
 * int param_1 = obj.get(key);
 * obj.put(key,value);
 */