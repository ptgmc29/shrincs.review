import java.math.BigInteger;
public class Probe {
  public static void main(String[] a) {
    int[] ks = {-1,-2,-3,-4,-5,-6,-9,-15};
    for (int v : ks) {
      BigInteger k = BigInteger.valueOf(v);
      System.out.println(v + " bitLength=" + k.bitLength() + " testBit0=" + k.testBit(0) + " testBit1=" + k.testBit(1) + " testBit2=" + k.testBit(2) + " low32=" + (k.intValue() & 15) + " xor3k=" + k.shiftLeft(1).add(k).xor(k) + " bitLength3k=" + k.shiftLeft(1).add(k).bitLength());
    }
  }
}
