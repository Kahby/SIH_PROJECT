import java.util.*;
public class Main2{
    public static void bbs(int arr[]){
        for(int i=0;i<arr.length-1;i++){
            for(int j=0;j<arr.length-1-i;j++){
                if(arr[j]<arr[j+1]){
                    int temp=arr[j];
                    arr[j]=arr[j+1];
                    arr[j+1]=temp;
                }
            }
        }
    }
    public static void printarr(int arr[]){
        for(int i=0;i<arr.length;i++){
            System.out.print(arr[i]+" ");
        }
    }
    public static void SS(int arr[]){
        for(int i=0;i<arr.length-1;i++){
            int max = i;
            for(int j=i+1;j<arr.length;j++){
                if(arr[max]<arr[j]){
                    max=j;
                }
            }

            int temp=arr[max];
            arr[max]=arr[i];
            arr[i]=temp;
        }
    }
    public static void IS(int arr[]){
        for(int i=0;i<arr.length;i++){
            int j=i;
            while(j>0 && arr[j-1]>arr[j]){
                int temp=arr[j-1];
                arr[j-1]=arr[j];
                arr[j]=temp;
                j--;
            }
        }
    }

    public static Boolean monotonic(ArrayList<Integer> nums){
        int sum=1;
        
        int si=0;
        int ei=nums.size()-1;
        //inc
        while(si<=ei){
            if(nums.get(si)>=nums.get(ei)){
                sum=sum+1;
            }
            else{
                sum--;
            }
            si++;
            ei--;
        }
        
        int s=0;
        
        int left=1;
        int right=nums.size()-1;
        //inc
        while(left<=right){
            if(nums.get(left)<=nums.get(right)){
                s=s+1;
            }
            else{
                s--;
            }
            left++;
            right--;
        }
        if(sum==nums.size() || s==nums.size()){

            return true;

        }

        return false;
        
        
    }
    public static void main(String args[]){
        ArrayList<Integer> num1=new ArrayList<>();
        num1.add(5);
        
        num1.addFirst(6);
        num1.addLast(9);
        num1.addLast(1);
        System.out.print(num1);
        System.out.println(monotonic(num1));
    }

    public static void mergesort(int arr[],int si,int ei){
        if (si>=ei) {
            return;
            
        }
        int mid=si+(ei-si)/2;
        mergesort(arr,si,mid);
        mergesort(arr,mid+1,ei);
        merge(arr,si,mid,ei);


    }
    public static void merge(int arr[],int si,int mid,int ei){
        int temp[]=new int[ei-si+1];
        int i=si;
        int j=mid+1;
        int k=0;
        while(i<=mid && j<=ei){
            if (arr[i] < arr[j]) {
                temp[k]=arr[i];
                i++;

                
            }
            else{
                temp[k]=arr[j];
                j++;
            }
            k++;
        }
        while(i<=mid){
            temp[k++]=arr[i++];
        }
        while(j<=ei){
            temp[k++]=arr[j++];
        }
        for(k=0,i=si;k<temp.length; k++,i++){
            arr[i]=temp[k];

        }
    }
    public static void quicksort(int arr[],int si,int ei){

        if(si>=ei){
            return;
        }
        int pidx=pivot(arr,si,ei);
        quicksort(arr,si,pidx-1);
        quicksort(arr,pidx+1,ei);
    }
    public static int pivot(int arr[],int si,int ei){
        int pivot=arr[ei];
        int i=si-1;
        for(int j=si;j<ei;j++){
            if(arr[j] <= pivot){
                i++;
                int temp=arr[j];
                arr[j]=arr[i];
                arr[i]=temp;
            }
        }
        i++;
        int temp=pivot;
        arr[ei]=arr[i];
        arr[i]=temp;
        return i;
    }
    public static int SRA(int arr[],int target,int si,int ei){
        int mid=si+(ei-si)/2;
        if(si>ei){
            return -1;
        }
        if(arr[mid]==target){
            return mid;
        }
        if(arr[si]<=arr[mid]){
            if(arr[si] <= target && target<=arr[mid] ){
                return SRA(arr,target,si,mid-1);
            }
            else{
                return SRA(arr,target,mid+1,ei);
            }

        }
        else{
            if(arr[mid]<=target && target<=arr[ei]){
                return SRA(arr,target,mid+1,ei);
            }
            else{
                return SRA(arr,target,si,mid-1);
            }


        }
    }

    public static void TowerHanoi(int n,String start,String helper,String destination){
        if(n==1){
            System.out.println("transfer disk "+ n +"from"+ start +"to"+ destination);
        }
        else{


            TowerHanoi(n-1,start,destination,helper);
            System.out.println(" transfer disk "+ n +" from "+ start +" to "+ destination);
            TowerHanoi(n-1,helper,start,destination);

        }
        

    }

    public static void SUBSTR(String str,int idx,String ans){
        if(idx==str.length()){
            System.out.print(ans);

            return;

        }
        SUBSTR(str,idx+1,ans);
        SUBSTR(str,idx+1,ans+str.charAt(idx));


    }

    public static void nqueen(char board[][],int row){
        if(row==board.length){
            print(board);
            return;
        }
        for(int j=0;j<board.length;j++){
            if(isSafe(board, row, j)){
                board[row][j]='Q';
                nqueen(board,row+1);
                board[row][j]='x';
            }
        }
        


    }
    public static Boolean isSafe(char board[][],int row,int col){
        for(int i=row-1; i>=0; i--){
            if(board[i][col]=='Q'){
                return false;

            }

              
        }
        for(int i=row-1,j=col-1;i>=0 && j>=0;i--,j--){
            if(board[i][j]=='Q'){
                return false;
            }
        }
        for(int i=row-1,j=col+1;i>=0 && j<board.length;i--,j++){
            if(board[i][j]=='Q'){
                return false;
            }
        }
        return true;


    }

    public static  
    public static void print(char board[][]){
        System.out.println("----------Chess Board-----------");
        for(int i=0;i<board.length;i++){
            for(int j=0;j<board.length;j++){
                System.out.print(board[i][j]+" ");
            }System.out.println();
        }
        
    }

    public static void findper(String str,String ans){

        if(str.length==0){
            System.out.print(ans);
            return;
        }
        for(int i=0;i<str.length;i++){
            char curr=str.charAt(i);
            String nstr=str.substring(0,i)+str.substring(i+1);
            findper(nstr,ans+curr);

        }
        

    }
    public static int Gridways(int n,int m,int i,int j){
        if(i==n-1 && j==m-1){
            return 1;

        }
        else if(i==n || j==m){
            return 0;
        }
        int gridx=Gridways(n,m,i+1,j);
        int gridy=Gridways(n,m,i,j+1);
        
        return gridx+gridy;

    }
    
    
    public static boolean IsSafe(int sudoku[][],int row,int col,int digit){
        //row
        for(int i=0;i<9;i++){
            if(sudoku[i][col]==digit){
                return false;
            }

        }
        //column
        for(int j=0;j<9;j++){
            if(sudoku[row][j]==digit){
                return false;
            }
        }
        //matrix3x3
        int sr=(row/3)*3;
        int sc=(col/3)*3;
        for(int i=sr;i<sr+3;i++){
            for(int j=sc;j<sc+3;j++){
                if(sudoku[i][j]==digit){
                    return false;
                }
            }
        }
        //col
        return true;
            
    }
    public static boolean sudokusolver(int sudoku[][],int row,int col){
        //base case
        if(row==9){
            return true;
        }
        

        //recursion
        int nextrow=row;
        int nextcol=col+1;

        if(nextcol==9){
            nextrow=row+1;
            nextcol=0;
        }
        for(int digit=0;digit<=9;digit++){
            if(IsSafe(sudoku[][],row,col,digit)){
                sudoku[row][col]=digit;
                if(sudokusolver(sudoku,nextrow,nextcol)){
                    return true;
                }
                sudoku[row][col]=0;

            }
        }
        return false;



    }



    public static void majorityele(int arr[],int si,int ei){
        

        for(int i=0;i<arr.length;i++){
            int count=1;
            
            for(int j=i+1;j<arr.length;j++){
                
                if(arr[i]==arr[j]){
                    count=count+1;
                }
                
                

                
                
            }
            if(count>ei/2){
                System.out.print(arr[i]);
                return;
            }
            
            
            
            
            
            

        }
        System.out.println("no majority");
    }
    



    

    
    public static void mainn(String args[]){
        int arr[]={5,6,8,-2,0};
        int n=4;
        char board[][]=new char[n][n];
        for(int i=0;i<n;i++){
            for(int j=0;j<n;j++){
                board[i][j]='x';
            }
        }
        nqueen(board,0);
    }
}