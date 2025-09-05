public static int dec(int n){
    if(n==1){
        return 1;
    }
    int nm1=dec(n-1);
    int fac=n*nm1;
    return fac;
    
 }
 public static int nnatural(int n){
    if(n==1){
        return 1;
    }
    int nm1=nnatural(n-1);
    int sum=n+nm1;
    return sum;
 }
public static int nfib(int n){
    if(n==0||n==1){
        return n;
    }
    int fibnm1=nfib(n-1);
    int fibnm2=nfib(n-2);
    int fibn=fibnm1+fibnm2;
    return fibn;
}
public static boolean IS(int arr[],int i){
    if(i==arr.length-1){
        return true;
    }
    if(arr[i]>arr[i+1]){
        return false;
    }
    return IS(arr,i+1);
}
public static int FA(int arr[],int k,int i){
    if(i==arr.length){
        return -1;
    }
    if(arr[i]==k){
        return i;
    }
    return FA(arr,k,i+1);
}
public static int xtpn(int x,int n){
    if(n==0){
        return 1;
    }
    int xtpnm=xtpn(x,n-1);
    int xn=x*xtpnm;
    return xn;

}
public static int power(int x,int n){
    if(n==0){
        return 1;
    
    }

    int halfpower=power(x,n/2);
    int half=halfpower*halfpower;

    if(n%2 != 0){
        half=half*x;
    }
    return half;

}
public static void RD(String str,int idx,boolean map[],StringBuilder newstr){
    if(idx==str.length()){
        System.out.print(newstr);
        return;
    }
    char currChar=str.charAt(idx);
    if(map[currChar-a]==true){
        RD(str,idx+1,map,newstr);
        return;
    }
    else{
        map[currChar-a]=true;
        RD(str,idx+1,map,newstr.append(currChar));
        return;
    }
}
public static int FP(int n){
    if(n==1||n==2){
        return n;
    }
    int single=FP(n-1);
    int pair=(n-1)*FP(n-2);
    int total = single+pair;
    return total;
}
public static int tiling(int n){
    if(n==0|| n==1){
        return 1;
    }
    //vertical 
    int vertical = tiling(n-1);
    //horizontal
    int horizontal = tiling(n-2);
    int total = vertical + horizontal;
    return total;

}

public static void alloccur(int arr[],int idx,StringBuilder str,int key){

    if(idx==arr.length){
        System.out.print(str);
        return;
    }
    if(key==arr[idx]){
        
        alloccur(arr,idx+1,str.append(idx),key);
        
    }
}

public static int length(String str,int idx){
    
    int strlen=0;
    char ch=

}
public static void main(String args[]){
    int arr[]={1,2,3,4,2};
    StringBuilder str=new StringBuilder();
    
    alloccur(arr,0,str,2);
}