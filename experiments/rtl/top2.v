// Second parameterised test design (studies S10-S19).
//
// top.v stays untouched so that S01-S09 remain reproducible. top2 is a
// superset that also exposes the implementation STYLE of the same function,
// the number of I/O pins and the clocking structure, and a SEED that changes
// the circuit without changing its size (noise replicas for statistics/ML).
//
//   LANES, HETERO   LFSR/accumulator lanes as in top.v (lane.v)
//   SEED            changes every lane's constants (same size, other content)
//   MULT_LANES      16x16 multiply-accumulate lanes
//   MULT_STYLE      0 = synthesis decides (DSP)   1 = use_dsp="no" (LUTs)
//   NBRAM, MEMFILE  1024x32 initialised block-RAM banks as in top.v
//   MEM_N           extra 32-bit wide memories of MEM_DEPTH words
//   MEM_STYLE       0 = block   1 = distributed (LUTRAM)   2 = registers
//   SR_N, SR_LEN    shift-register chains (1 bit wide, SR_LEN deep)
//   SR_STYLE        0 = SRL allowed   1 = srl_style="register" (flip-flops)
//   IO_W            width of din/dout = number of used I/O pins / 2
//   NCLK            number of clock domains (each extra one: divided clock on a BUFG
//                   or, with MMCM=1, an MMCM output)
//   MMCM            1 = 7-series MMCME2_BASE generates up to 4 extra clocks
`timescale 1ns/1ps
`default_nettype none

module top2 #(
    parameter integer LANES      = 0,
    parameter integer HETERO     = 1,
    parameter integer SEED       = 0,
    parameter integer MULT_LANES = 0,
    parameter integer MULT_STYLE = 0,
    parameter integer NBRAM      = 0,
    parameter         MEMFILE    = "bram_init.mem",
    parameter integer MEM_N      = 0,
    parameter integer MEM_DEPTH  = 512,
    parameter integer MEM_STYLE  = 0,
    parameter integer SR_N       = 0,
    parameter integer SR_LEN     = 64,
    parameter integer SR_STYLE   = 0,
    parameter integer IO_W       = 1,
    parameter integer NCLK       = 1,
    parameter integer MMCM       = 0
) (
    input  wire            clk,
    input  wire [IO_W-1:0] din,
    output reg  [IO_W-1:0] dout
);
    function integer clog2;
        input integer v;
        integer t;
        begin
            t = v - 1;
            for (clog2 = 0; t > 0; clog2 = clog2 + 1) t = t >> 1;
        end
    endfunction

    reg [IO_W-1:0] din_q = {IO_W{1'b0}};
    always @(posedge clk) din_q <= din;

    reg [31:0] cnt = 32'd0;
    always @(posedge clk) cnt <= cnt + 32'd1;

    // ---------------- clock domains ----------------
    wire [NCLK-1:0] dclk;
    assign dclk[0] = clk;
    generate
        if (NCLK > 1 && MMCM != 0) begin : g_mmcm
            wire fb, fb_b;
            wire [3:0] co;
            MMCME2_BASE #(
                .CLKIN1_PERIOD(10.0), .CLKFBOUT_MULT_F(10.0), .DIVCLK_DIVIDE(1),
                .CLKOUT0_DIVIDE_F(10.0), .CLKOUT1_DIVIDE(12), .CLKOUT2_DIVIDE(14), .CLKOUT3_DIVIDE(16)
            ) u_mmcm (
                .CLKIN1(clk), .CLKFBIN(fb_b), .CLKFBOUT(fb), .CLKFBOUTB(),
                .CLKOUT0(co[0]), .CLKOUT0B(), .CLKOUT1(co[1]), .CLKOUT1B(),
                .CLKOUT2(co[2]), .CLKOUT2B(), .CLKOUT3(co[3]), .CLKOUT3B(),
                .CLKOUT4(), .CLKOUT5(), .CLKOUT6(), .LOCKED(),
                .PWRDWN(1'b0), .RST(1'b0)
            );
            BUFG u_fb (.I(fb), .O(fb_b));
            genvar c;
            for (c = 1; c < NCLK; c = c + 1) begin : C
                if (c <= 4) begin : m
                    BUFG u_b (.I(co[c-1]), .O(dclk[c]));
                end else begin : d
                    reg t = 1'b0;
                    always @(posedge clk) t <= ~t;
                    BUFG u_b (.I(t), .O(dclk[c]));
                end
            end
        end else if (NCLK > 1) begin : g_div
            genvar c;
            for (c = 1; c < NCLK; c = c + 1) begin : C
                reg [3:0] t = 4'd0;
                always @(posedge clk) t <= t + c;
                BUFG u_b (.I(t[3]), .O(dclk[c]));
            end
        end
    endgenerate

    // ---------------- logic lanes ----------------
    wire [LANES > 0 ? LANES-1 : 0 : 0] lq;
    generate
        if (LANES > 0) begin : g_lanes
            genvar i;
            for (i = 0; i < LANES; i = i + 1) begin : L
                lane #(.IDX(i + SEED * 100003), .HETERO(HETERO), .MULT(0))
                    u (.clk(dclk[i % NCLK]), .din(din_q[i % IO_W]), .q(lq[i]));
            end
        end else begin : g_nolanes
            assign lq = 1'b0;
        end
    endgenerate

    // ---------------- multiply-accumulate lanes ----------------
    wire [MULT_LANES > 0 ? MULT_LANES-1 : 0 : 0] mq;
    generate
        genvar j;
        for (j = 0; j < MULT_LANES; j = j + 1) begin : M
            reg [31:0] s = 32'h1234_5678 ^ (j * 32'h9E37_79B9) ^ SEED;
            always @(posedge clk) s <= {s[30:0], s[31] ^ s[21] ^ s[1] ^ s[0] ^ din_q[j % IO_W]};
            if (MULT_STYLE == 0) begin : dsp
                reg [31:0] acc = 32'd0;
                always @(posedge clk) acc <= acc + s[15:0] * (s[31:16] ^ (j * 7 + 3));
                assign mq[j] = ^acc;
            end else begin : lut
                (* use_dsp = "no" *) reg [31:0] acc = 32'd0;
                always @(posedge clk) acc <= acc + s[15:0] * (s[31:16] ^ (j * 7 + 3));
                assign mq[j] = ^acc;
            end
        end
        if (MULT_LANES == 0) begin : g_nomult
            assign mq = 1'b0;
        end
    endgenerate

    // ---------------- initialised block RAM (as top.v) ----------------
    wire bram_par;
    generate
        if (NBRAM > 0) begin : g_bram
            localparam integer DEPTH = NBRAM * 1024;
            localparam integer AW    = clog2(DEPTH);
            (* ram_style = "block" *) reg [31:0] mem [0:DEPTH-1];
            initial $readmemh(MEMFILE, mem);
            reg  [31:0]   rd   = 32'd0;
            reg  [AW-1:0] addr = {AW{1'b0}};
            wire          we   = din_q[0] & cnt[AW];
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

    // ---------------- styled memories ----------------
    localparam integer MAW = clog2(MEM_DEPTH);
    wire [MEM_N > 0 ? MEM_N-1 : 0 : 0] memq;
    generate
        genvar m;
        for (m = 0; m < MEM_N; m = m + 1) begin : MEM
            reg [MAW-1:0] wa = {MAW{1'b0}};
            reg [MAW-1:0] ra = {MAW{1'b0}};
            reg [31:0]    rd = 32'd0;
            always @(posedge clk) begin
                wa <= wa + 1'b1;
                ra <= ra + (2 * m + 1) + din_q[m % IO_W];
            end
            if (MEM_STYLE == 0) begin : blk
                (* ram_style = "block" *) reg [31:0] r [0:MEM_DEPTH-1];
                always @(posedge clk) begin
                    if (din_q[m % IO_W]) r[wa] <= cnt ^ (m * 32'h0101_0101);
                    rd <= r[ra];
                end
            end else if (MEM_STYLE == 1) begin : dist
                (* ram_style = "distributed" *) reg [31:0] r [0:MEM_DEPTH-1];
                always @(posedge clk) begin
                    if (din_q[m % IO_W]) r[wa] <= cnt ^ (m * 32'h0101_0101);
                    rd <= r[ra];
                end
            end else begin : regs
                (* ram_style = "registers" *) reg [31:0] r [0:MEM_DEPTH-1];
                always @(posedge clk) begin
                    if (din_q[m % IO_W]) r[wa] <= cnt ^ (m * 32'h0101_0101);
                    rd <= r[ra];
                end
            end
            assign memq[m] = ^rd;
        end
        if (MEM_N == 0) begin : g_nomem
            assign memq = 1'b0;
        end
    endgenerate

    // ---------------- shift-register chains ----------------
    // Every chain needs a DIFFERENT input net: with identical inputs Vivado
    // merges the equivalent registers and the XOR reduction of identical chains
    // cancels to a constant, so all chains are removed (seen in S15 v1 with
    // SR_N = 64 > 32: chains k and k+32 had the same input).
    wire [SR_N > 0 ? SR_N-1 : 0 : 0] srq;
    function [31:0] srmask;           // distinct constant mask per chain
        input integer x;
        reg [31:0] h;
        begin
            h = x * 32'h9E37_79B9 + 32'h7F4A_7C15 + SEED;
            h = (h ^ (h >> 15)) * 32'h85EB_CA6B;
            srmask = (h ^ (h >> 13)) | 32'h0000_0101;
        end
    endfunction
    generate
        genvar k;
        for (k = 0; k < SR_N; k = k + 1) begin : SR
            if (SR_STYLE == 0) begin : srl
                reg [SR_LEN-1:0] r = {SR_LEN{1'b0}};
                always @(posedge clk) r <= {r[SR_LEN-2:0], din_q[k % IO_W] ^ (^(cnt & srmask(k)))};
                assign srq[k] = r[SR_LEN-1];
            end else begin : ff
                (* srl_style = "register" *) reg [SR_LEN-1:0] r = {SR_LEN{1'b0}};
                always @(posedge clk) r <= {r[SR_LEN-2:0], din_q[k % IO_W] ^ (^(cnt & srmask(k)))};
                assign srq[k] = r[SR_LEN-1];
            end
        end
        if (SR_N == 0) begin : g_nosr
            assign srq = 1'b0;
        end
    endgenerate

    // ---------------- outputs ----------------
    wire misc = (^mq) ^ (^memq) ^ (^srq) ^ bram_par ^ cnt[31];
    integer b, i2;
    reg [IO_W-1:0] nxt;
    always @* begin
        for (b = 0; b < IO_W; b = b + 1) begin
            nxt[b] = din_q[b] ^ misc;
            for (i2 = b; i2 < LANES; i2 = i2 + IO_W)
                nxt[b] = nxt[b] ^ lq[i2];
        end
    end
    always @(posedge clk) dout <= nxt;
endmodule

`default_nettype wire
