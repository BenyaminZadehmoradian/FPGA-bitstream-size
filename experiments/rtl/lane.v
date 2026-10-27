`timescale 1ns/1ps
`default_nettype none

// One lane: 32-bit Galois LFSR feeding a 32-bit accumulator.
module lane #(
    parameter integer IDX    = 0,
    parameter integer HETERO = 0,
    parameter integer MULT   = 0
) (
    input  wire clk,
    input  wire din,
    output wire q
);
    // simple integer hash of the lane index (constant-folded at elaboration)
    function [31:0] hash;
        input integer x;
        reg [31:0] h;
        begin
            h = x * 32'h9E37_79B9 + 32'h7F4A_7C15;
            h = (h ^ (h >> 15)) * 32'h85EB_CA6B;
            h = h ^ (h >> 13);
            hash = h;
        end
    endfunction

    localparam [31:0] SEED  = hash(IDX) | 32'h1;                       // always differs per lane
    localparam [31:0] TAPS  = HETERO ? (hash(IDX + 77) | 32'h8000_0001) : 32'h8020_0003;
    localparam [31:0] CONST = HETERO ? hash(IDX + 991) : 32'h9E37_79B9;
    localparam integer ROT  = HETERO ? ((IDX % 29) + 1) : 7;

    reg [31:0] s   = SEED;
    reg [31:0] acc = 32'd0;
    always @(posedge clk) begin
        s <= (s >> 1) ^ ({32{s[0]}} & TAPS) ^ {31'd0, din};
        if (MULT != 0)
            acc <= acc + (s[15:0] * (s[31:16] ^ CONST[15:0]));
        else
            acc <= acc + (s ^ {acc[ROT-1:0], acc[31:ROT]}) + CONST;
    end
    assign q = ^acc;
endmodule


`default_nettype wire
