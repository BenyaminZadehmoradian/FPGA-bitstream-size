// Wrapper that turns real open-source cores into a 3-pin test design
// (clk, din, dout) so that they fit any package, like top.v.
//
//   CORE  0 = PicoRV32 (rtl/third_party/picorv32, ISC licence)
//         1 = SHA-256  (rtl/third_party/sha256, secworks, BSD-2)
//         2 = AES      (rtl/third_party/aes,    secworks, BSD-2)
//         3 = mix: N PicoRV32 + N SHA-256 + N AES
//   N     number of instances of the core (homogeneous replication)
//   P_*   PicoRV32 configuration (ENABLE_MUL, ENABLE_FAST_MUL, ENABLE_DIV,
//         COMPRESSED_ISA, BARREL_SHIFTER, ENABLE_REGS_16_31, ENABLE_COUNTERS)
//
// Every instance gets its own pseudo-random stimulus (32-bit LFSR seeded per
// instance and mixed with din) and all outputs are XOR-reduced into dout, so
// synthesis cannot remove or merge instances. PicoRV32 executes the random
// words it reads as instructions - the logic is complete, the program is not
// meaningful (it does not have to be: only the configuration data matters).
`timescale 1ns/1ps

module stim #(parameter [31:0] SEED = 32'h1) (
    input  wire        clk,
    input  wire        din,
    output reg  [31:0] s
);
    initial s = SEED | 32'h1;
    always @(posedge clk) s <= {s[30:0], s[31] ^ s[21] ^ s[1] ^ s[0] ^ din};
endmodule

module real_top #(
    parameter integer CORE   = 0,
    parameter integer N      = 1,
    parameter integer P_MUL      = 0,
    parameter integer P_FAST_MUL = 0,
    parameter integer P_DIV      = 0,
    parameter integer P_COMPRESSED = 0,
    parameter integer P_BARREL   = 0,
    parameter integer P_REGS16   = 1,
    parameter integer P_COUNTERS = 1
) (
    input  wire clk,
    input  wire din,
    output reg  dout
);
    reg din_q = 1'b0;
    always @(posedge clk) din_q <= din;

    localparam integer NPICO = (CORE == 0 || CORE == 3) ? N : 0;
    localparam integer NSHA  = (CORE == 1 || CORE == 3) ? N : 0;
    localparam integer NAES  = (CORE == 2 || CORE == 3) ? N : 0;

    wire [NPICO > 0 ? NPICO-1 : 0 : 0] pq;
    wire [NSHA  > 0 ? NSHA-1  : 0 : 0] sq;
    wire [NAES  > 0 ? NAES-1  : 0 : 0] aq;

    genvar i;
    generate
        // ---------------- PicoRV32 ----------------
        for (i = 0; i < NPICO; i = i + 1) begin : PICO
            wire [31:0] s;
            stim #(.SEED(32'h1000_0001 + i * 32'h9E37_79B9)) u_s (.clk(clk), .din(din_q), .s(s));
            reg resetn = 1'b0;
            always @(posedge clk) resetn <= resetn | s[3];
            wire        trap, mem_valid, mem_instr, mem_la_read, mem_la_write;
            wire [31:0] mem_addr, mem_wdata, mem_la_addr, mem_la_wdata;
            wire [3:0]  mem_wstrb, mem_la_wstrb;
            picorv32 #(
                .ENABLE_MUL(P_MUL), .ENABLE_FAST_MUL(P_FAST_MUL), .ENABLE_DIV(P_DIV),
                .COMPRESSED_ISA(P_COMPRESSED), .BARREL_SHIFTER(P_BARREL),
                .ENABLE_REGS_16_31(P_REGS16), .ENABLE_COUNTERS(P_COUNTERS),
                .CATCH_ILLINSN(0), .CATCH_MISALIGN(0)
            ) u_cpu (
                .clk(clk), .resetn(resetn), .trap(trap),
                .mem_valid(mem_valid), .mem_instr(mem_instr), .mem_ready(s[0] | s[7]),
                .mem_addr(mem_addr), .mem_wdata(mem_wdata), .mem_wstrb(mem_wstrb),
                .mem_rdata(s),
                .mem_la_read(mem_la_read), .mem_la_write(mem_la_write),
                .mem_la_addr(mem_la_addr), .mem_la_wdata(mem_la_wdata), .mem_la_wstrb(mem_la_wstrb),
                .pcpi_valid(), .pcpi_insn(), .pcpi_rs1(), .pcpi_rs2(),
                .pcpi_wr(1'b0), .pcpi_rd(32'd0), .pcpi_wait(1'b0), .pcpi_ready(1'b0),
                .irq(32'd0), .eoi(), .trace_valid(), .trace_data()
            );
            reg r = 1'b0;
            always @(posedge clk) r <= trap ^ mem_valid ^ mem_instr ^ (^mem_addr) ^ (^mem_wdata) ^ (^mem_wstrb)
                                       ^ mem_la_read ^ mem_la_write ^ (^mem_la_addr);
            assign pq[i] = r;
        end

        // ---------------- SHA-256 ----------------
        for (i = 0; i < NSHA; i = i + 1) begin : SHA
            wire [31:0] s;
            stim #(.SEED(32'h2000_0003 + i * 32'h85EB_CA6B)) u_s (.clk(clk), .din(din_q), .s(s));
            reg [511:0] blk = 512'd0;
            always @(posedge clk) blk <= {blk[479:0], s};     // block shifted in 32 bits per cycle
            wire ready, digest_valid;
            wire [255:0] digest;
            sha256_core u_sha (
                .clk(clk), .reset_n(1'b1),
                .init(s[2] & s[9]), .next(s[4] & s[11]), .mode(s[5]),
                .block(blk), .ready(ready), .digest(digest), .digest_valid(digest_valid)
            );
            reg r = 1'b0;
            always @(posedge clk) r <= (^digest) ^ ready ^ digest_valid;
            assign sq[i] = r;
        end

        // ---------------- AES ----------------
        for (i = 0; i < NAES; i = i + 1) begin : AES
            wire [31:0] s;
            stim #(.SEED(32'h3000_0005 + i * 32'hC2B2_AE35)) u_s (.clk(clk), .din(din_q), .s(s));
            reg [255:0] key = 256'd0;
            reg [127:0] blk = 128'd0;
            always @(posedge clk) begin
                key <= {key[223:0], s};
                blk <= {blk[95:0], s ^ 32'h6A09_E667};
            end
            wire ready, result_valid;
            wire [127:0] result;
            aes_core u_aes (
                .clk(clk), .reset_n(1'b1),
                .encdec(s[1]), .init(s[3] & s[13]), .next(s[6] & s[17]),
                .ready(ready), .key(key), .keylen(s[8]),
                .block(blk), .result(result), .result_valid(result_valid)
            );
            reg r = 1'b0;
            always @(posedge clk) r <= (^result) ^ ready ^ result_valid;
            assign aq[i] = r;
        end
        if (NPICO == 0) begin : g_nopico assign pq = 1'b0; end
        if (NSHA  == 0) begin : g_nosha  assign sq = 1'b0; end
        if (NAES  == 0) begin : g_noaes  assign aq = 1'b0; end
    endgenerate

    always @(posedge clk) dout <= din_q ^ (^pq) ^ (^sq) ^ (^aq);
endmodule
