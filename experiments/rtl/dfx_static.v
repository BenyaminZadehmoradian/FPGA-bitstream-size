// Static part for the DFX study (S07). The reconfigurable partition is the
// instance u_rp of module `rm`, which is a black box during static synthesis.
`timescale 1ns/1ps
`default_nettype none
module top (
    input  wire clk,
    input  wire din,
    output reg  dout
);
    reg din_q = 1'b0;
    reg [15:0] cnt = 16'd0;
    always @(posedge clk) begin
        din_q <= din;
        cnt   <= cnt + 16'd1;
    end
    wire q_rp;
    rm u_rp (.clk(clk), .din(din_q), .q(q_rp));
    always @(posedge clk) dout <= q_rp ^ cnt[15];
endmodule

(* black_box *)
module rm (
    input  wire clk,
    input  wire din,
    output wire q
);
endmodule
`default_nettype wire
