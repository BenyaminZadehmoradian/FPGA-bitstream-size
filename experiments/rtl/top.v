// Universal parameterised test design for the bitstream-size experiments.
//
// One RTL file, many circuits: every study selects a circuit by overriding the
// parameters below with synth_design -generic. Only three top-level ports are
// used (clk, din, dout) so the design fits any package; all internal logic is
// XOR-reduced into dout so that nothing is optimised away.
//
//   LANES      number of LFSR/accumulator lanes (LUT + FF + carry logic)
//   HETERO     0 = homogeneous lanes (same taps/rotation/constant, only the
//                  initial seed differs)  1 = every lane has different taps,
//                  rotation and constant (heterogeneous logic content)
//   MULT_LANES number of extra lanes that use a 16x16 multiplier (-> DSP)
//   NBRAM      number of 1024x32 block-RAM banks (one RAMB36 each on 7-series)
//              contents come from bram_init.mem (generated per run)
//   COUNTER    1 = include a free-running 32-bit counter
`timescale 1ns/1ps
`default_nettype none
// requires lane.v

module top #(
    parameter integer LANES      = 0,
    parameter integer HETERO     = 0,
    parameter integer MULT_LANES = 0,
    parameter integer NBRAM      = 0,
    parameter integer COUNTER    = 0,
    parameter         MEMFILE    = "bram_init.mem"
) (
    input  wire clk,
    input  wire din,
    output reg  dout
);
    // synchronised input
    reg din_q = 1'b0;
    always @(posedge clk) din_q <= din;

    // ---------------- free-running counter ----------------
    reg [31:0] cnt = 32'd0;
    wire       cnt_bit;
    generate
        if (COUNTER != 0 || NBRAM > 0) begin : g_cnt
            always @(posedge clk) cnt <= cnt + 32'd1;
            assign cnt_bit = cnt[31];
        end else begin : g_nocnt
            assign cnt_bit = 1'b0;
        end
    endgenerate

    // ---------------- logic lanes ----------------
    wire lane_par;
    generate
        if (LANES > 0) begin : g_lanes
            wire [LANES-1:0] q;
            genvar i;
            for (i = 0; i < LANES; i = i + 1) begin : L
                lane #(.IDX(i), .HETERO(HETERO), .MULT(0)) u (.clk(clk), .din(din_q), .q(q[i]));
            end
            assign lane_par = ^q;
        end else begin : g_nolanes
            assign lane_par = 1'b0;
        end
    endgenerate

    // ---------------- multiplier (DSP) lanes ----------------
    wire mult_par;
    generate
        if (MULT_LANES > 0) begin : g_mult
            wire [MULT_LANES-1:0] q;
            genvar j;
            for (j = 0; j < MULT_LANES; j = j + 1) begin : M
                lane #(.IDX(j + 4096), .HETERO(1), .MULT(1)) u (.clk(clk), .din(din_q), .q(q[j]));
            end
            assign mult_par = ^q;
        end else begin : g_nomult
            assign mult_par = 1'b0;
        end
    endgenerate

    // ---------------- block RAM banks ----------------
    // One wide memory of NBRAM*1024 words x 32 bit. It is a real RAM (it has a
    // write port driven from din) so that an all-zero initial content cannot
    // be optimised into a constant.
    wire bram_par;
    generate
        if (NBRAM > 0) begin : g_bram
            localparam integer DEPTH = NBRAM * 1024;
            localparam integer AW    = (DEPTH <= 1024)  ? 10 :
                                       (DEPTH <= 2048)  ? 11 :
                                       (DEPTH <= 4096)  ? 12 :
                                       (DEPTH <= 8192)  ? 13 :
                                       (DEPTH <= 16384) ? 14 :
                                       (DEPTH <= 32768) ? 15 :
                                       (DEPTH <= 65536) ? 16 : 17;
            (* ram_style = "block" *) reg [31:0] mem [0:DEPTH-1];
            initial $readmemh(MEMFILE, mem);
            reg  [31:0]   rd   = 32'd0;
            reg  [AW-1:0] addr = {AW{1'b0}};   // wraps at DEPTH-1 (no divider)
            wire          we   = din_q & cnt[AW];
            always @(posedge clk) addr <= (addr == DEPTH - 1) ? {AW{1'b0}} : addr + 1'b1;
            always @(posedge clk) begin
                if (we) mem[addr] <= cnt ^ 32'hA5A5_5A5A;
                rd <= mem[addr];
            end
            assign bram_par = ^rd;
        end else begin : g_nobram
            assign bram_par = 1'b0;
        end
    endgenerate

    always @(posedge clk) dout <= din_q ^ cnt_bit ^ lane_par ^ mult_par ^ bram_par;
endmodule


`default_nettype wire
