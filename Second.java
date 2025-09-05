public class Second{
    public static void Trprw(int arr[]){
        int leftmax[]=new int[arr.length];
        leftmax[0]=arr[0];
        for(int i=1;i<arr.length;i++){
            leftmax[i]=Math.max(arr[i],leftmax[i-1]);
        }
        int rightmax[]=new int[arr.length];
        rightmax[(arr.length) - 1]=arr[(arr.length) - 1];
        for(int i=arr.length-2;i>=0;i--){
            rightmax[i]=Math.max(arr[i],rightmax[i+1]);
        }
        int trappedwater = 0;
        for (int i = 0; i < arr.length; i++) {
            int waterlvl = Math.min(rightmax[i], leftmax[i]);
            trappedwater += waterlvl - arr[i]; // Corrected calculation
        }
        System.out.print(trappedwater);
    }
    public static void main(String args[]){
        int arr[]={4,2,0,6,2,5};
        Trprw(arr);
    }
}