import java.util.PriorityQueue;

public class heappriority{
    // static class Student implements Comparable<Student>{
    //     int roll;
    //     int grade;
    //     public Student(int roll, int grade){
    //         this.roll = roll;
    //         this.grade = grade;
    //     }
    //     @Override
    //     public int compareTo(Student s2){
    //         return this.grade - s2.grade;
    //     }
    // }
    // public static void main(String[] args){
    //     PriorityQueue<Student> pq=new PriorityQueue<>(Comparator.reverseOrder());
    //     pq.add(new Student(1, 90));
    //     pq.add(new Student(2, 85));
    //     pq.add(new Student(3, 95));
    //     pq.add(new Student(4, 80));
    //     pq.add(new Student(5, 92));
    //     while(!pq.isEmpty()){
    //         System.out.println("Roll: " + pq.peek().roll + ", Grade: " + pq.peek().grade);
    //         pq.remove();
    //     }
    // }
    // part 2
    // static class Heap{
    //     ArrayList<Integer> arr=new ArrayList<>();
    //     public void add(int i){
    //         arr.add(i);
    //         int x=arr.size()-1;
    //         int par=(x-1)/2;
    //         while(arr.get(x)<arr.get(par)){
    //             int temp=arr.get(x);
    //             arr.set(x,arr.get(par));
    //             arr.set(par,temp);
    //             x=par;
    //             par=(x-1)/2;
    //         }
    //     }
    //     public int peek(){
    //         if(arr.size()==0){
    //             return -1;
    //         }
    //         else{
    //             return arr.get(0);
    //         }
    //     }
    //     private void heapify(int i){
    //         int left=2*i+1;
    //         int right=2*i+2;
    //         int min=i;
    //         if(left<arr.size() && arr.get(min)>arr.get(left)){
    //             min=left;
    //         }
    //         if(right<arr.size() && arr.get(min)>arr.get(right)){
    //             min=right;
    //         }
    //         if(min!=i){
    //             int temp=arr.get(i);
    //             arr.set(i,arr.get(min));
    //             arr.set(min,temp);
    //             heapify(min);
    //         }
    //     }
    //     public int remove(){
    //         int data=arr.get(0);
    //         //swap
    //         int temp=arr.get(0);
    //         arr.set(0,arr.get(arr.size()-1));
    //         arr.set(arr.size()-1,temp);
    //         //remove last element
    //         arr.remove(arr.size()-1);
    //         //heapify
    //         heapify(0);
    //         return data;

    //     }
    //     public boolean isEmpty(){
    //         return arr.size()==0;
    //     }
    // }
    // public static void main(String args[]){
    //     Heap h=new Heap();
    //     h.add(1);
    //     h.add(9);
    //     h.add(1000);
    //     h.add(6);
    //     while(!h.isEmpty()){
    //         System.out.println(h.remove());
    //     }
    // }
    // 
    // static class Point implements Comparable<Point>{
    //     int x;
    //     int y;
    //     int distSq;
    //     int idx;
    //     public Point(int x,int y,int dist,int idx){
    //         this.x=x;
    //         this.y=y;
    //         this.distSq=distSq;
    //         this.idx=idx;
    //     }
    //     @Override
    //     public int compareTo(Point p2){
    //         return this.distSq-p2.distSq;
    //     }
    // }
    // public static void main(String args[]){
    //     int pts[][]={{3,3},{5,-1},{-2,4}};
    //     int k=2;
    //     PriorityQueue<Point> pq=new PriorityQueue<>();
    //     for(int i=0;i<pts.length;i++){
    //         int distSq=pts[i][0]*pts[i][0]+pts[i][1]*pts[i][1];
    //         pq.add(new Point(pts[i][0], pts[i][1], distSq, i));
    //     }
    //     for(int i=0;i<k;i++){
    //         System.out.println(pq.remove().idx);
    //     }

    // }
    // public static void main(String args[]){
    //     int ropes[]={2,3,3,4,6};
    //     PriorityQueue<Integer> pq=new PriorityQueue<>();
    //     for(int i=0;i<ropes.length;i++){
    //         pq.add(ropes[i]);
    //     }
    //     int cost=0;
    //     while(pq.size()>1){
    //         int min=pq.remove();
    //         int min2=pq.remove();
    //         cost += min+min2;
    //         pq.add(min+min2);
    //     }
    //     System.out.println(cost);
    // }
    // static class Row implements Comparable<Row>{
    //     int soldier;
    //     int idx;
    //     public Row(int soldier,int idx){
    //         this.soldier=soldier;
    //         this.idx=idx;
    //     }
    //     @Override
    //     public int compareTo(Row r2){
    //         if(this.soldier==r2.soldier){
    //             return this.idx-r2.idx;
    //         }
    //         return this.soldier-r2.soldier;
    //     }
    // }
    // public static void main(String args[]){
    //     int k=2;
    //     int army[][]={{1,0,0,0},{1,1,1,1},{1,0,0,0},{1,0,0,0}};
    //     PriorityQueue<Row> pq=new PriorityQueue<>();
    //     for(int i=0;i<army.length;i++){
    //         int count=0;
    //         for(int j=0;j<army[0].length;j++){
    //             if(army[i][j]==1){
    //                 count++;
    //             }
    //         }
    //         pq.add(new Row(count,i));
    //     }
    //     for(int i=0;i<k;i++){
    //         System.out.println(pq.remove().idx);
    //     }
    // }
    static class Pair implements Comparable<Pair>{
        int val;
        int idx;
        public Pair(int val,int idx){
            this.val=val;
            this.idx=idx;
        }
        @Override
        public int compareTo(Pair p2){
            return p2.val-this.val;
        }
    }
    public static void main(String args[]){
        int arr[]={1,3,-1,-3,5,3,6,7};
        int k=3;
        int res[]=new int[arr.length-k+1];
        PriorityQueue<Pair> pq=new PriorityQueue<>();
        for(int i=0;i<k;i++){
            pq.add(new Pair(arr[i],i));

        }
        res[0]=pq.peek().val;
        for(int i=k;i<arr.length;i++){
            while(pq.size()>0 && pq.peek().idx<=(i-k)){
                pq.remove();
            }
            pq.add(new Pair(arr[i],i));
            res[i-k+1]=pq.peek().val;
        }
        for(int i=0;i<res.length;i++){
            System.out.print(res[i]);
        }

    }


}