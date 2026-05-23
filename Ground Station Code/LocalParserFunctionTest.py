"""
Testing payload string parsing
- Use bmp390 sensor with STM32 board and construct a binary sensor packet (format/parsing logic),
ensure this is done over UART comm
- Read UART port with python simultaneously and build a parsing function
- Test payload string with a fusion of sensors ensuring classification and compatibility
"""

"""1. Test with .bin file and understand parsing"""

def parse_packet(byte):
    """Parse a single 8-bit packet."""
    direction = (byte >> 7) & 0x01       # bit 7
    control = (byte >> 5) & 0x03         # bits 6-5
    sign = (byte >> 4) & 0x01            # bit 4
    nibble = byte & 0x0F                  # bits 3-0
    return direction, control, sign, nibble

def reconstruct_value(packets):
    """Reconstruct the original signed 16-bit value from 4 packets."""
    if len(packets) != 4:
        raise ValueError("Exactly 4 packets are required")

    nibbles = [0]*4
    for byte in packets:
        _, control, _, nibble = parse_packet(byte)
        nibbles[control] = nibble

    # Combine nibbles into bytes
    lsbyte = (nibbles[1] << 4) | nibbles[0]  # lower byte
    msbyte = (nibbles[3] << 4) | nibbles[2]  # upper byte

    value = (msbyte << 8) | lsbyte

    # Apply sign (check first packet's sign bit)
    if (packets[0] >> 4) & 0x01:
        value -= 1 << 16  # convert to signed 16-bit

    return value

# --- Main ---
with open("packet.bin", "rb") as f:
    raw_bytes = f.read()

print("Parsed Packets:")
for i, b in enumerate(raw_bytes):
    direction, control, sign, nibble = parse_packet(b)
    print(f"Packet {i}: Direction={direction}, Control={control}, Sign={sign}, Nibble={nibble:04b}")

reconstructed = reconstruct_value(raw_bytes)
print("\nReconstructed 16-bit value:", reconstructed)