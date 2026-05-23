#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <time.h>

void create_rf_packets(int16_t value, uint8_t packets[4], uint8_t direction) {
    uint8_t lsbyte = value & 0xFF;
    uint8_t msbyte = (value >> 8) & 0xFF;

    packets[0] = (direction << 7) | (0b00 << 5) | ((value < 0 ? 1 : 0) << 4) | (lsbyte & 0x0F); // LSByte lower
    packets[1] = (direction << 7) | (0b01 << 5) | ((value < 0 ? 1 : 0) << 4) | ((lsbyte >> 4) & 0x0F); // LSByte upper
    packets[2] = (direction << 7) | (0b10 << 5) | ((value < 0 ? 1 : 0) << 4) | (msbyte & 0x0F); // MSByte lower
    packets[3] = (direction << 7) | (0b11 << 5) | ((value < 0 ? 1 : 0) << 4) | ((msbyte >> 4) & 0x0F); // MSByte upper
}

int main() {
    srand((unsigned int)time(NULL));

    int16_t value = 10; // random signed 16-bit number
    uint8_t packets[4];

    create_rf_packets(value, packets, 1); // direction = 1 (Red Robin)

    FILE *f = fopen("packet.bin", "wb");
    if (!f) {
        printf("Error opening file\n");
        return 1;
    }

    fwrite(packets, sizeof(uint8_t), 4, f);
    fclose(f);

    printf("Generated value: %d\n", value);
    printf("Packets (binary):\n");
    for (int i = 0; i < 4; i++) {
        for (int b = 7; b >= 0; b--) {
            printf("%d", (packets[i] >> b) & 1);
        }
        printf("\n");
    }

    return 0;
}