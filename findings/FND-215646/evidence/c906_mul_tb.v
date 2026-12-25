`timescale 1ns/1ps
module tb;
reg clk=0, rst_b=0; always #5 clk=~clk;
reg [19:0] func=0; reg [63:0] s0=0, s1=0; reg sel=0;
wire full, stall, cmplt, cmplt_dp, wbv; wire [63:0] data; wire [5:0] preg;
aq_iu_mul dut(.cp0_iu_icg_en(1'b0), .cp0_yy_clk_en(1'b1), .cpurst_b(rst_b), .forever_cpuclk(clk),
 .idu_iu_ex1_dst_preg(6'd5), .idu_iu_ex1_func(func), .idu_iu_ex1_mult_dp_sel(sel), .idu_iu_ex1_mult_sel(sel),
 .idu_iu_ex1_src0(s0), .idu_iu_ex1_src1(s1), .idu_iu_ex1_src2(64'd0), .idu_mult_ex1_gateclk_sel(sel),
 .ifu_iu_warm_up(1'b0), .pad_yy_icg_scan_en(1'b0), .rtu_iu_mul_wb_grant(1'b1), .rtu_iu_mul_wb_grant_for_full(1'b1),
 .rtu_yy_xx_flush_fe(1'b0), .iu_idu_mult_full(full), .iu_idu_mult_issue_stall(stall), .iu_rtu_ex1_mul_cmplt(cmplt),
 .iu_rtu_ex1_mul_cmplt_dp(cmplt_dp), .iu_rtu_ex3_mul_data(data), .iu_rtu_ex3_mul_preg(preg), .iu_rtu_ex3_mul_wb_vld(wbv));
integer ex1, lat, fd, r; reg [63:0] a, b; reg [19:0] f; reg [127:0] nm;
initial #2000000 begin $display("TIMEOUT"); $finish; end
initial begin
  #22 rst_b=1;
  fd=$fopen("ops.txt","r");
  while (!$feof(fd)) begin
    r=$fscanf(fd,"%h %h %h\n", f, a, b);
    @(negedge clk); func=f; s0=a; s1=b; sel=1; ex1=1; lat=0; #1;
    while (stall) begin @(negedge clk); ex1=ex1+1; end
    @(posedge clk); #1 sel=0; lat=ex1;
    while (!wbv && lat<20) begin @(posedge clk); #1 lat=lat+1; end
    $display("%h %016h %016h ex1=%0d lat=%0d res=%016h", f, a, b, ex1, lat+1, data);
    @(negedge clk);
  end
  $finish;
end
endmodule
