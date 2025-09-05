public class BackTrackingRev {
    // public static void mergesort(int arr[],int si,int ei){
    //     if(si>=ei){
    //         return;
    //     }
    //     int mid=(si+ei)/2;
    //     mergesort(arr,si,mid);
    //     mergesort(arr,mid+1,ei);
    //     merge(arr,si,mid,ei);
    // }
    // public static void merge(int arr[],int si,int mid,int ei){
    //     int temp[]=new int[ei-si+1];
    //     int i=si;
    //     int j=mid+1;
    //     int k=0;
    //     while(i<=mid && j<=ei){
    //         if(arr[i]<arr[j]){
    //             temp[k++]=arr[i++];
    //         }
    //         else{
    //             temp[k++]=arr[j++];
    //         }
    //     }
    //     while(i<=mid){
    //         temp[k++]=arr[i++];
    //     }
    //     while(j<=ei){
    //         temp[k++]=arr[j++];
    //     }
    //     for(k=0,i=si;k<temp.length;k++,i++){
    //         arr[i]=temp[k];
    //     }
    // }
    // public static void quicksort(int arr[],int si,int ei){
    //     if(si>=ei){
    //         return;
    //     }
    //     int pidx=pivot(arr,si,ei);
    //     quicksort(arr,si,pidx-1);
    //     quicksort(arr,pidx+1,ei);
    // }
    // public static int SRA(int arr[],int target,int si ,int ei){
    //     int mid=(si+ei)/2;
    //     if(si>ei){
    //         return -1;
    //     }
    //     if(arr[mid]==target){
    //         return mid;
    //     }
    //     if(arr[si]<=arr[mid]){
    //         if(arr[si]<=target && target<=arr[mid]){
    //             return SRA(arr,target,si,mid-1);
    //         }
    //         else{
    //             return SRA(arr,target,mid+1,ei);
    //         }
    //     }
    //     else{
    //         if(arr[mid]<=target && target<=arr[ei]){
    //             return SRA(arr,target,mid+1,ei);
    //         }
    //         else{
    //             return SRA(arr,target,si,mid-1);
    //         }
    //     }
    // }
    // public static void TOH(int n,String start,String helper,String end){
    //     if(n==1){
    //         System.out.println("Transfer disk"+n+"from"+start+"to"+end);
    //     }
    //     else{
    //         TOH(n,start,end,helper);
    //         System.out.println("Transfer disk"+n+"from"+start+"to"+end);
    //         TOH(n,helper,start,end);
    //     }
    // }
    // public static void SUBSTR(String str,int idx,String ans){
    //     if(idx==str.length()){
    //         System.out.println(ans);
    //         return;
    //     }
    //     SUBSTR(str, idx+1, ans);
    //     SUBSTR(str, idx+1, ans+str.charAt(idx));

    // }
    public static void nqueen(int chessboard[][],int row){
        if(row==chessboard.length){
            printboard(chessboard);
            return;
        }
        for(int j=0;j<chessboard.length;j++){
            if(isSafe(chessboard,row,j)){
                chessboard[row][j]='Q';
                nqueen(chessboard,row+1);
                chessboard[row][j]='X';
            }
        }
    }
    public static boolean isSafe()
}
