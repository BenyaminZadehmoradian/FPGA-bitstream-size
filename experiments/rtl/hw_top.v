// Board-safe design for the optional hardware study (S09, 7-series only).
// It has NO user I/O ports at all: the clock comes from the internal
// configuration oscillator (STARTUPE2.CFGMCLK, ~65 MHz) and the result is kept
// in a DONT_TOUCH register, so programming it cannot drive any board pin.
// Unused pins stay at the bitstream default (weak pull-down).
// requires lane.v
`timescale 1ns/1ps
`default_nettype none
module hw_top #(
    parameter integer LANES  = 0,
    parameter integer HETERO = 1
) ();
    wire cfgmclk;
    STARTUPE2 #(.PROG_USR("FALSE"), .SIM_CCLK_FREQ(0.0)) u_startup (
        .CFGCLK(), .CFGMCLK(cfgmclk), .EOS(), .PREQ(),
        .CLK(1'b0), .GSR(1'b0), .GTS(1'b0), .KEYCLEARB(1'b1), .PACK(1'b0),
        .USRCCLKO(1'b0), .USRCCLKTS(1'b1), .USRDONEO(1'b1), .USRDONETS(1'b1)
    );
    wire clk;
    BUFG u_bufg (.I(cfgmclk), .O(clk));

    reg [7:0] cnt = 8'd0;
    always @(posedge clk) cnt <= cnt + 8'd1;

    wire par;
    generate
        if (LANES > 0) begin : g
            wire [LANES-1:0] q;
            genvar i;
            for (i = 0; i < LANES; i = i + 1) begin : L
                lane #(.IDX(i), .HETERO(HETERO), .MULT(0)) u (.clk(clk), .din(cnt[7]), .q(q[i]));
            end
            assign par = ^q;
        end else begin : g0
            assign par = cnt[7];
        end
    endgenerate

    (* dont_touch = "true" *) reg keep = 1'b0;
    always @(posedge clk) keep <= par;
endmodule
`default_nettype wire
