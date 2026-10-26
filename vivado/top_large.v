// Larger design: N parallel LFSR/multiply lanes plus a BRAM-backed lookup,
// XOR-reduced to a single output so nothing is optimised away.
// Change LANES to scale utilisation up or down.
module top #(
    parameter integer LANES = 64
) (
    input  wire clk,
    input  wire din,
    output wire led
);
    reg  [31:0] lfsr [0:LANES-1];
    reg  [31:0] acc  [0:LANES-1];
    wire [LANES-1:0] bits;

    genvar i;
    generate
        for (i = 0; i < LANES; i = i + 1) begin : g
            initial lfsr[i] = 32'hACE1_0000 + i;
            always @(posedge clk) begin
                lfsr[i] <= {lfsr[i][30:0], lfsr[i][31] ^ lfsr[i][21] ^ lfsr[i][1] ^ lfsr[i][0] ^ din};
                acc[i]  <= acc[i] + (lfsr[i][15:0] * lfsr[i][31:16]);
            end
            assign bits[i] = ^acc[i];
        end
    endgenerate

    // BRAM-backed table with non-trivial init content
    (* ram_style = "block" *) reg [31:0] rom [0:4095];
    integer k;
    initial for (k = 0; k < 4096; k = k + 1) rom[k] = k * 32'h9E37_79B9;
    reg [31:0] rom_q;
    always @(posedge clk) rom_q <= rom[acc[0][11:0]];

    assign led = ^bits ^ ^rom_q;
endmodule
