import java.util.*;
public class Main{
    public static void MAXSUBARR(int number[]){
        int cs=0;
        int ms=Integer.MIN_VALUE;
        int prefix[] = new int[number.length];
        prefix[0]=number[0];
        for(int i=1;i<number.length;i++){
            prefix[i]=prefix[i-1]+number[i];
        }
        for(int i=0;i<number.length;i++){
            for(int j = i+1;j<number.length;j++){
                cs = i==0?prefix[j]: prefix[j]-prefix[i-1];
                ms = Math.max(cs,ms);
                
            }
        }
        System.out.print(ms);
    }

    public static void main(String args[]){
        int number[] = {1,-2,6,-1,3};
        MAXSUBARR(number);

    }
}