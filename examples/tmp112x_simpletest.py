# SPDX-FileCopyrightText: 2017 Scott Shawcroft, written for Adafruit Industries
# SPDX-FileCopyrightText: Copyright (c) 2026 mrv96
#
# SPDX-License-Identifier: Unlicense

# TESTED WITH FT232H
# import os
# os.environ["BLINKA_FT232H"] = "1"

import board
from adafruit_bus_device.i2c_device import I2CDevice

from tmp112x import TMP112X_I2C_ADDRESS, TMP112x

if __name__ == "__main__":
    tmp112_device = TMP112x(I2CDevice(board.I2C(), TMP112X_I2C_ADDRESS))
    print("Extended mode:", tmp112_device.get_set_extended_mode())
    print("Temperature limit low:", tmp112_device.get_set_temperature_limit_low())
    print("Temperature limit high:", tmp112_device.get_set_temperature_limit_high())
    print("Temperature:", tmp112_device.get_temperature())
