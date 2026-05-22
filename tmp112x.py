# SPDX-FileCopyrightText: 2017 Scott Shawcroft, written for Adafruit Industries
# SPDX-FileCopyrightText: Copyright (c) 2026 mrv96
#
# SPDX-License-Identifier: MIT
"""
`tmp112x`
================================================================================

CircuitPython module for the TMP112x high-accuracy, low-power digital temperature sensor.


* Author(s): mrv96

Implementation Notes
--------------------

**Hardware:**

* Texas Instruments `TMP112x High-Accuracy, Low-Power, Digital Temperature Sensors
  <https://www.ti.com/product/TMP112>`_

**Software and Dependencies:**

* Adafruit CircuitPython firmware for the supported boards:
  https://circuitpython.org/downloads

# * Adafruit's Bus Device library: https://github.com/adafruit/Adafruit_CircuitPython_BusDevice
# * Adafruit's Register library: https://github.com/adafruit/Adafruit_CircuitPython_Register
"""

from typing import Optional
from warnings import warn

from adafruit_bus_device.i2c_device import I2CDevice
from adafruit_register.i2c_bit import ROBit, RWBit
from adafruit_register.i2c_bits import ROBits, RWBits
from adafruit_register.i2c_struct import ROUnaryStruct, UnaryStruct

__version__ = "0.0.0+auto.0"
__repo__ = "https://github.com/mrv96/CircuitPython_TMP112x.git"


TMP112X_I2C_ADDRESS = 0x48

TMP112X_REG_TEMPERATURE = 0x00
TMP112X_REG_CONFIGURATION = 0x01
TMP112X_REG_TLOW_LIMIT = 0x02
TMP112X_REG_THIGH_LIMIT = 0x03


class TMP112x:
    _temperature = ROUnaryStruct(TMP112X_REG_TEMPERATURE, ">h")
    _extended_mode = RWBit(TMP112X_REG_CONFIGURATION, 4, 2, False)
    alert = ROBit(TMP112X_REG_CONFIGURATION, 5, 2, False)
    conversion_rate = RWBits(2, TMP112X_REG_CONFIGURATION, 6, 2, False)
    shutdown_mode = RWBit(TMP112X_REG_CONFIGURATION, 8, 2, False)
    thermostat_mode = RWBit(TMP112X_REG_CONFIGURATION, 9, 2, False)
    polarity = RWBit(TMP112X_REG_CONFIGURATION, 10, 2, False)
    fault_queue = RWBits(2, TMP112X_REG_CONFIGURATION, 11, 2, False)
    convert_resolution = ROBits(2, TMP112X_REG_CONFIGURATION, 13, 2, False)
    one_shot = RWBit(TMP112X_REG_CONFIGURATION, 15, 2, False)
    _temperature_limit_low = UnaryStruct(TMP112X_REG_TLOW_LIMIT, ">h")
    _temperature_limit_high = UnaryStruct(TMP112X_REG_THIGH_LIMIT, ">h")

    def __init__(self, i2c: I2CDevice) -> None:
        self.i2c_device = i2c
        self.extended_mode = False

    def __raw_to_temperature(self, value: int, extended: Optional[bool] = None) -> float:
        if extended is None:
            extended = self.extended_mode
        data_bits = 13 if extended else 12
        sign = bool(value & 0x8000)
        temperature = value >> (16 - data_bits)
        if sign:
            temperature -= 1 << data_bits
        return temperature * 0.0625

    def __temperature_to_raw(self, value: float, extended: Optional[bool] = None) -> int:
        if extended is None:
            extended = self.extended_mode
        raw = round(value / 0.0625) << (3 if extended else 4)
        return raw & 0xFFFF

    def get_temperature(self) -> float:
        raw = self._temperature
        extended = bool(raw & 0x01)
        if extended:
            if not self.extended_mode:
                warn("Temperature data is extended but extended mode is not enabled")
        elif self.extended_mode:
            warn("Temperature data is not extended but extended mode is enabled")
        return self.__raw_to_temperature(raw, extended)

    def get_set_extended_mode(self, mode: Optional[bool] = None) -> Optional[bool]:
        if mode is None:
            self.extended_mode = self._extended_mode
            return self.extended_mode
        self.extended_mode = mode
        self._extended_mode = self.extended_mode

    def get_set_temperature_limit_low(self, value: Optional[float] = None) -> Optional[float]:
        if value is None:
            return self.__raw_to_temperature(self._temperature_limit_low)
        self._temperature_limit_low = self.__temperature_to_raw(value)

    def get_set_temperature_limit_high(self, value: Optional[float] = None) -> Optional[float]:
        if value is None:
            return self.__raw_to_temperature(self._temperature_limit_high)
        self._temperature_limit_high = self.__temperature_to_raw(value)
