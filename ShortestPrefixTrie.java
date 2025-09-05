// public class Trie {
//     // static class Node{
//     //     Node[] children=new Node[26];
//     //     boolean eow=false;
//     //     Node(){
//     //         for(int i=0;i<26;i++){
//     //             children[i]=null;
//     //         }
//     //     }

//     // }
//     // public static Node root=new Node();
//     // public static void insert(String word){
//     //     Node curr=root;
//     //     for(int i=0;i<word.length();i++){
//     //         int idx=word.charAt(i)-'a';
//     //         if(curr.children[idx]==null){
//     //             curr.children[idx]=new Node();
//     //         }
//     //         curr=curr.children[idx];
//     //     }
//     //     curr.eow=true;
//     // }
//     // public static boolean search(String key){
//     //     Node curr=root;
//     //     for(int level=0;level<key.length();level++){
//     //         int idx=key.charAt(level)-'a';
//     //         if(curr.children[idx]==null){
//     //             return false;
//     //         }
//     //         curr=curr.children[idx];
//     //     }
//     //     return curr.eow;
//     // }
//     // public static boolean WordBreak(String key){
//     //     if(key.length()==0){
//     //         return true;
//     //     }
//     //     for(int i=1;i<=key.length();i++){
//     //         if(search(key.substring(0,i)) && WordBreak(key.substring(i))){
//     //             return true;
//     //         }
//     //     }
//     //     return false;
//     // }
//     // public static void main(String args[]){
//     //     String words[]={"the","a","there","their","any","thee"};
//     //     for(int i=0;i<words.length;i++){
//     //         insert(words[i]);
//     //     }
//     //     String key="ther";
//     //     System.out.println(WordBreak(key));

//     // }
//     static class Node{
//         Node[] children=new Node[26];
//         boolean eow=false;
//         int freq;
//         Node(){
//             for(int i=0;i<26;i++){
//                 children[i]=null;
//             }
//             freq=1;
//         }
//     }
//     public static Node root=new Node();
//     public static void insert(String word){
//         Node curr=root;
//         for(int i=0;i<word.length();i++){
//             int idx=word.charAt(i)-'a';
//             if(curr.children[idx]==null){
//                 curr.children[idx]=new Node();
//             }
//             else{
//                 curr.children[idx].freq++;
//             }
//             curr=curr.children[idx];
//         }
//         curr.eow=true;

//     }
//     public static void main(String args[]){
//         String arr[]={"zebra","dove","duck","dog"};
//         for(int i=0;i<arr.length;i++){
//             insert(arr[i]);
//         }

//     }
// }
public class ShortestPrefixTrie {

    static class Node {
        Node[] children = new Node[26];
        boolean eow = false;
        int freq;

        Node() {
            for (int i = 0; i < 26; i++) {
                children[i] = null;
            }
            freq = 1;
        }
    }

    public static Node root = new Node();

    public static void insert(String word) {
        Node curr = root;
        for (int i = 0; i < word.length(); i++) {
            int idx = word.charAt(i) - 'a';
            if (curr.children[idx] == null) {
                curr.children[idx] = new Node();
            } else {
                curr.children[idx].freq++;
            }
            curr = curr.children[idx];
        }
        curr.eow = true;
    }

    public static void findPrefix(String word) {
        Node curr = root;
        StringBuilder prefix = new StringBuilder();
        for (int i = 0; i < word.length(); i++) {
            int idx = word.charAt(i) - 'a';
            curr = curr.children[idx];
            prefix.append(word.charAt(i));
            if (curr.freq == 1) {
                break;
            }
        }
        System.out.println("Prefix for \"" + word + "\" is \"" + prefix.toString() + "\"");
    }

    public static void main(String args[]) {
        String arr[] = {"zebra", "dove", "duck", "dog"};
        for (int i = 0; i < arr.length; i++) {
            insert(arr[i]);
        }
        root.freq = -1;

        System.out.println("Finding shortest unique prefixes:");
        for (int i = 0; i < arr.length; i++) {
            findPrefix(arr[i]);
        }
    }
}