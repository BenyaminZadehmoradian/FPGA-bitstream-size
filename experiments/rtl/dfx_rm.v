// Reconfigurable module for the DFX study (S07). Each RM is this module
// synthesised out-of-context with different parameters (-generic), so all RMs
// share the same ports. requires lane.v
`timescale 1ns/1ps
`default_nettype none
module rm #(
    parameter integer LANES  = 0,   // 0 -> just a counter
    parameter integer HETERO = 0
) (
    input  wire clk,
    input  wire din,
    output wire q
);
    generate
        if (LANES == 0) begin : g_cnt
            reg [23:0] c = 24'd0;
            always @(posedge clk) c <= c + {23'd0, din} + 24'd1;
            assign q = c[23];
        end else begin : g_lanes
            wire [LANES-1:0] l;
            genvar i;
            for (i = 0; i < LANES; i = i + 1) begin : L
                lane #(.IDX(i), .HETERO(HETERO), .MULT(0)) u (.clk(clk), .din(din), .q(l[i]));
            end
            assign q = ^l;
        end
    endgenerate
endmodule
`default_nettype wire
