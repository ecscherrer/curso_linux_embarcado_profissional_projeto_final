#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <string.h>
#include <unistd.h>
#include <gpiod.h>

int main (void)
{
	static const char *const chip_path = "/dev/gpiochip0";
	struct gpiod_chip *chip;

	chip = gpiod_chip_open(chip_path);
	gpiod_chip_close(chip);

	printf("Teste compilacao\n");
	return EXIT_SUCCESS;
}
