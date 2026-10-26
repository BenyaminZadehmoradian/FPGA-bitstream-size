// Minimal design: one LED driven by a slow counter.
// Used to show that the uncompressed full-bitstream size does not depend on the design.
module top (
    input  wire clk,
    output wire led
);
    reg [25:0] cnt = 26'd0;
    always @(posedge clk) cnt <= cnt + 1'b1;
    assign led = cnt[25];
endmodule
