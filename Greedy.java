import java.util.*;
// public class Greedy{
//     public static void CourseSel(int start[],int end[]){
//         ArrayList<Integer> arr=new ArrayList<>();
//         int acti[][]=new int[start.length][3];
//         for(int i=0;i<start.length;i++){
//             acti[i][0]=i;
//             acti[i][1]=start[i];
//             acti[i][2]=end[i];
//         }
//         Arrays.sort(acti,Comparator.comparingDouble(o->o[2]));
//         int maxact=1;
//         int lastact=acti[0][2];
//         arr.add(acti[0][0]);
//         System.out.println(acti[0][2]);
//         for(int i=1;i<end.length;i++){
//             if(acti[i][1]>=lastact){
//                 arr.add(i);
//                 maxact++;
//                 lastact=acti[i][2];
//                 System.out.println(acti[i][2]);
//             }
//         }
//         for(int i=0;i<arr.size();i++){
//             System.out.print(arr.get(i)+" ");
//         }
        
//     }
//     public static void main(String args[]){
//         int start[]={100,200,1000,2000};
//         int end[]={200,1300,1250,3200};
//         CourseSel(start,end);
//     }
// }
// public class Greedy {
//     public static void ActSelection(int start[],int end[]){
//         ArrayList<Integer> arr=new ArrayList<>();
//         int maxAct=0;//
//         //1st activity
//         maxAct=1;
//         arr.add(0);
//         int lastend=end[0];
//         for(int i=1;i<end.length;i++){
//             if(start[i]>=lastend){
//                 arr.add(i);
//                 maxAct++;
//                 lastend=end[i];
//             }
//         }
//         System.out.println(maxAct);
//         for(int i=0;i<arr.size();i++){
//             System.out.print("A"+arr.get(i)+" ");
//         }
//     }
//     public static void ActSelection(){
//         int start[]={1,3,0,5,8,5};
//         int end[]={2,4,6,7,9,9};
//         int acti[][]=new int[start.length][3];
//         for(int i=0;i<start.length;i++){
//             acti[i][0]=i;
//             acti[i][1]=start[i];
//             acti[i][2]=end[i];

//         }
//         Arrays.sort(acti,Comparator.comparingDouble(o ->o[2]));
//         ArrayList<Integer> arr=new ArrayList<>();
//         int maxAct=0;//
//         //1st activity
//         maxAct=1;
//         arr.add(acti[0][0]);
//         int lastend=acti[0][2];
//         for(int i=1;i<end.length;i++){
//             if(acti[i][1]>=lastend){
//                 arr.add(i);
//                 maxAct++;
//                 lastend=acti[i][2];
//             }
//         }
//         System.out.println(maxAct);
//         for(int i=0;i<arr.size();i++){
//             System.out.print("A"+arr.get(i)+" ");
//         }
//     }

//     public static void FracKnapsack(){
//         int val[]={60,100,120};
//         int weight[]={10,20,30};
//         int MaxWeight=50;
//         double ratio[][]=new double[val.length][2];
//         for(int i=0;i<weight.length;i++){
//             ratio[i][0]=i;
//             ratio[i][1]=val[i]/(double)weight[i];
//         }
//         Arrays.sort(ratio,Comparator.comparingDouble(o ->o[1]));
//         int LeftCapacity=MaxWeight;
//         int finalval=0;
//         for(int i=val.length-1;i>=0;i--){
//             int idx = (int) ratio[i][0];
//             if(LeftCapacity>=weight[idx]){
//                 finalval += val[idx];
//                 LeftCapacity -= weight[idx];
//             }
//             else{
//                 finalval+=(ratio[i][1]*LeftCapacity);
//                 LeftCapacity=0;
//                 break;
//             }
            

//         }
//         System.out.println(finalval);

//     }
//     public static void main(String[] args) {
        
//         FracKnapsack();
//     }
// }
public class Greedy{
    public static void main(String args[]){
        int n=4;
        int m=6;
        Integer costver[]={2,1,3,1,4};
        Integer costhz[]={4,1,2};
        Arrays.sort(costhz,Collections.reverseOrder());
        Arrays.sort(costver,Collections.reverseOrder());
        int hp=1;
        int vp=1;
        int h=0;
        int v=0;
        int cost=0;
        while(h<costhz.length && v<costver.length){
            if(costhz[h]>=costver[v]){
                cost+=costhz[h]*vp;
                hp++;
                h++;
    
            }
            else{
                cost+=costver[v]*hp;
                vp++;
                v++;
            }
        }
        while(h<costhz.length){
            cost+=costhz[h]*vp;
            hp++;
            h++;
        }
        while(v<costver.length){
            cost+=costver[v]*hp;
            vp++;
            v++;
        }
        System.out.print(cost);
    }
}

