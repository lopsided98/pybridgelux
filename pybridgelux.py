#!/usr/bin/env python3

from typing import Sequence
import serial
import struct
from enum import IntEnum
from collections.abc import Buffer, Iterable
import sys

HEADER = 0x68


class Command(IntEnum):
    READ = 0x03
    WRITE = 0x10


class Register(IntEnum):
    CONF_LEVEL_CURRENT = 256
    CONF_LEVEL_CCT = 257
    DRIVER_CCT_RANGE = 258
    MINIMUM_DIM_RATIO = 259
    DIMMING_TO_OFF = 260
    SET_DIMMING_MODE = 262
    SET_OUTPUT_CHANNEL = 263
    SET_OTP_VALUE = 264
    SET_DIMMING_CURVE = 265
    SET_CCT_FREQUENCY = 266
    SET_STATIC_WHITE_CCT = 267
    SET_INTENSITY_FADE_TIME = 268
    SET_CCT_FADE_TIME = 269
    SET_DIM_VOLTAGE = 270
    GET_DIM_VOL_SETTING_RANGE = 271
    SET_MINIMUM_DIM_RATIO = 272
    SET_DIM_TO_OFF = 273
    SET_LINEAR_OTP_VALUE = 274
    SET_LINEAR_NTC_VALUE = 275
    SET_CONSTANT_LUMEN = 276
    SET_END_LIFE = 277
    SET_SOFT_START = 278
    SET_DIMMING_OUTPUT = 279
    SET_AUX_VOLTAGE = 280
    SET_OPP_POWER = 281
    SET_DIMMING_FADE_TIME = 282
    SET_CUSTOMER_CURVE_1_64 = 283
    SET_CUSTOMER_CURVE_65_128 = 284
    SET_CUSTOMER_CURVE_129_192 = 285
    SET_CUSTOMER_CURVE_193_256 = 286
    CH_RW_CUSTOMER_CURVER_REG_NUMBER = 32
    SET_DMX_START_ADDRESS = 299
    SET_DMX_ADDR_MODE = 300
    SET_DMX_DEVICE_LABEL = 301
    SET_DMX_SIGNAL_LOST_OUTPUT_LEVEL = 302
    SET_DMX_ADDRESS_MAPPING = 303
    SET_DMX_OUTPUT_STATUS = 304
    SET_LED_LUMEN_INFO = 305
    SET_DIM_VOL_NEGATIVE_LOGIC = 306
    DRIVER_MAX_POWER = 307
    SAVE_DATA_TO_EEPROM = 308
    SET_CV_CC_WORK_MODE = 309
    SET_CV_OUTPUT_VOLTAGE = 310
    SET_CALIBRATION_MODE = 2049
    SET_CALIBRATION_DATA = 2050
    SAVE_CALIBRATION_DATA = 2051
    SAVE_TO_DATA_FLASH = 1
    PRG_QUERY_COMPANY_INFO = 2305
    PRG_SET_TO_DRIVER_BUUD_RATE = 2306
    CHN_CURR_REG_ONLY_2CH = 2565
    CH1_CURR_REG_ONLY_2_4CH = 2566
    CH2_CURR_REG_ONLY_2_4CH = 2567
    CH3_CURR_REG_ONLY_4CH = 2568
    CH4_CURR_REG_ONLY_4CH = 2569
    MIN_DIMMING_RATIO = 2571
    DIM_CURVE_REG_ONLY_2CH = 2575
    OTP_REG = 2580
    DIM_MODE_REG_ONLY_2CH = 2581
    CH1_LEDVF_REG = 2582
    CH2_LEDVF_REG = 2583
    CH3_LEDVF_REG = 2584
    CH4_LEDVF_REG = 2585
    FW_ID_REG = 2586
    CH1_CURVE_FLAG_REG = 2591
    CH2_CURVE_FLAG_REG = 2592
    CH3_CURVE_FLAG_REG = 2593
    CH4_CURVE_FLAG_REG = 2594
    DRIVER_INFO_REG = 2596
    DRIVER_VOLT_RANGE_REG = 2597
    DRIVER_CURR_MAX_REG = 2598
    DRIVER_CURR_MIN_REG = 2599
    DRIVER_CH_STATUS_REG = 2600
    DMX_GROUP_CHANNAL_MAPPING_REG = 2601
    DMX_CH1_16BIT_POWER_ON_LEVEL_REG = 2604
    DMX_CH2_16BIT_POWER_ON_LEVEL_REG = 2605
    DMX_CH3_16BIT_POWER_ON_LEVEL_REG = 2606
    DMX_CH4_16BIT_POWER_ON_LEVEL_REG = 2607
    DMX_CH1_CH2_8BIT_POWER_ON_LEVEL_REG = 2608
    DMX_CH3_CH4_8BIT_POWER_ON_LEVEL_REG = 2609
    DMX_OVP_REG = 2611
    CH1_CUSTOMER_CURVE_REG = 20480
    CH2_CUSTOMER_CURVE_REG = 24576
    CH3_CUSTOMER_CURVE_REG = 28672
    CH4_CUSTOMER_CURVE_REG = 32768
    NV_INDEX_DEV_ID_REG = 2626
    NV_INDEX_START_ADDR_REG = 2628
    NV_INDEX_CURVE_REG = 2629
    NV_INDEX_MODE_REG = 2630
    NV_INDEX_DEVLAB_DATA_REG = 2632
    READ_REG_NUMBER = 1
    REG_NUM_1 = 1
    REG_NUM_2 = 2
    REG_NUM_3 = 3
    REG_NUM_4 = 4
    REG_NUM_5 = 5
    REG_NUM_6 = 6
    REG_NUM_7 = 7
    REG_NUM_8 = 8
    DMX_DEVICE_LABLE_NUMBER = 16
    READ_CUSTOMER_DIMMING_CURVE_REG_NUMBER = 100
    DMX_DEVICE_ID_REG_NUMBER = 2
    A2_B_WRITE_CURVE_DATA = 257
    A2_B_READ_CURVE_DATA = 273
    A2_B_WRITE_DIM_CURVE = 258
    A2_B_READ_DIM_CURVE = 274
    A2_B_WRITE_DIM_VOLTAGE = 259
    A2_B_READ_DIM_VOLTAGE = 275
    A2_B_WRITE_CURRENT = 4128
    A2_B_READ_CURRENT = 8224
    A2_B_WRITE_OFFSET_CURRENT = 5408
    A2_B_READ_OFFSET_CURRENT = 9504
    A2_B_WRITE_OTP_VALUE = 6176
    A2_B_READ_OTP_VALUE = 10272
    A2_B_READ_WRITE_ERROR = 6
    A2_B_WRITE_FLASH_ERROR = 3
    A2_B_RECOVER_DATA_ERROR = 4
    A2_B_READ_WRITE_SUCCESS = 5


def checksum(buf: Iterable[int]) -> int:
    checksum = 0
    for b in buf:
        checksum += b
    return checksum & 0xFFFF


def pack_packet(
    cmd: Command, start_addr: Register, register_num: int, content: bytes = bytes()
):
    if cmd == Command.WRITE:
        return (
            struct.pack(">BHHB", cmd, start_addr, register_num, len(content)) + content
        )
    else:
        return struct.pack(">BHH", cmd, start_addr, register_num) + content


def pack_frame(contents: Buffer):
    data = bytes((HEADER,)) + contents
    chk = checksum(data)
    return data + struct.pack(">H", chk)


def read_frame(port: serial.Serial):
    frame = bytearray()

    header = port.read(2)
    if len(header) != 2:
        raise RuntimeError("header timeout")
    if header[0] != HEADER:
        raise RuntimeError("wrong header")
    frame.extend(header)

    cmd = Command(header[1])
    if cmd == Command.READ:
        length = port.read(1)
        if len(length) != 1:
            raise RuntimeError("length timeout")
        length = length[0]
        frame.append(length)

        content = port.read(length)
    else:
        content = port.read(4)
    frame.extend(content)

    checksum_buf = port.read(2)
    if len(checksum_buf) != 2:
        raise RuntimeError("checksum timeout")
    frame.extend(checksum_buf)

    (expected_checksum,) = struct.unpack(">H", checksum_buf)
    actual_checksum = checksum(frame[:-2])

    if actual_checksum != expected_checksum:
        raise RuntimeError(
            f"checksum mismatch: expected: 0x{expected_checksum:02x}, got: 0x{actual_checksum:02x}"
        )
    return (cmd, content)


def read_register_raw(port: serial.Serial, register: Register, register_num: int = 1):
    send = pack_frame(pack_packet(Command.READ, register, register_num))
    port.write(send)
    cmd, content = read_frame(port)
    if cmd != Command.READ:
        raise RuntimeError("wrong command")
    return content


def read_register(port: serial.Serial, register: Register, register_num: int = 1):
    content = read_register_raw(port, register, register_num)
    if len(content) % 2 != 0:
        raise RuntimeError("odd number of register bytes")
    values = []
    for i in range(0, len(content), 2):
        values.append(int.from_bytes(content[i : i + 2], "big"))
    if len(values) != register_num:
        raise RuntimeError("wrong number of values")
    return values


def write_register_raw(
    port: serial.Serial, register: Register, content: bytes, register_num: int = 1
):
    send = pack_frame(pack_packet(Command.WRITE, register, 1, content))
    port.write(send)
    cmd, content = read_frame(port)
    if cmd != Command.WRITE:
        raise RuntimeError(f"wrong command: 0x{cmd:02x}")
    return content


def write_register(port: serial.Serial, register: Register, values: Sequence[int]):
    content = bytearray()
    for value in values:
        content.extend(int.to_bytes(value, 2, "big"))
    write_register_raw(port, register, bytes(content), len(values))


def read_driver_info(port: serial.Serial):
    contents = read_register_raw(port, Register.DRIVER_INFO_REG)
    led_series = contents[0]
    if led_series >= 33:
        (max_power,) = struct.unpack(">xH", contents)
    else:
        (max_power,) = struct.unpack(">xB", contents)
    return led_series, max_power


def read_channel_status(port: serial.Serial):
    contents = read_register_raw(port, Register.DRIVER_CH_STATUS_REG)
    return struct.unpack(">BB", contents)


def read_load_voltage_range(port: serial.Serial):
    contents = read_register_raw(port, Register.DRIVER_VOLT_RANGE_REG)
    if len(contents) == 4:
        return struct.unpack(">HH", contents)
    else:
        return struct.unpack(">BB", contents)


def read_max_current_setting(port: serial.Serial):
    return read_register(port, Register.DRIVER_CURR_MAX_REG)[0]


def read_min_current_setting(port: serial.Serial):
    return read_register(port, Register.DRIVER_CURR_MIN_REG)[0]


def read_firmware_version(port: serial.Serial):
    return read_register(port, Register.FW_ID_REG)[0]


def read_min_dim_ratio(port: serial.Serial):
    return read_register(port, Register.MINIMUM_DIM_RATIO)[0] & 0xFF


def read_dim_to_off(port: serial.Serial):
    return read_register(port, Register.DIMMING_TO_OFF)[0] & 0xFF


def read_current(port: serial.Serial):
    return read_register(port, Register.CONF_LEVEL_CURRENT, 5)


def read_lbr_dimming_voltage_setting_range(port: serial.Serial):
    return read_register(port, Register.GET_DIM_VOL_SETTING_RANGE, 2)


def read_lbr_dimming_voltage_range(port: serial.Serial):
    return read_register(port, Register.SET_DIM_VOLTAGE, 4)


def write_lbr_level_current(port: serial.Serial, currents_mA: Sequence[int]):
    write_register(port, Register.CONF_LEVEL_CURRENT, currents_mA)


def write_lbr_min_dim_ratio(port: serial.Serial, min_dim_ratio: int):
    write_register(port, Register.MINIMUM_DIM_RATIO, (min_dim_ratio,))


def write_lbr_dimming_voltage_range(
    port: serial.Serial,
    light_off_mV: int,
    light_on_mV: int,
    dimming_min_mV: int,
    dimming_max_mV: int,
):
    write_register(
        port,
        Register.SET_DIM_VOLTAGE,
        (light_off_mV, light_on_mV, dimming_min_mV, dimming_max_mV),
    )


def write_lbr_dimming_to_off(port: serial.Serial, enabled: bool):
    write_register(port, Register.DIMMING_TO_OFF, (enabled,))


# Unsupported commands


def read_lbr_dimming_mode(port: serial.Serial):
    return read_register(port, Register.SET_DIMMING_MODE)[0] & 0xFF


def read_lbr_output_channel_enable(port: serial.Serial):
    return read_register(port, Register.SET_OUTPUT_CHANNEL)[0] & 0xFF


def read_lbr_cct_frequency(port: serial.Serial):
    return read_register(port, Register.SET_CCT_FREQUENCY)[0]


def write_channel_output(
    port: serial.Serial, channel_num: int, channel_output_flag: int
):
    return write_register_raw(
        port, Register.DRIVER_CH_STATUS_REG, bytes((channel_num, channel_output_flag))
    )


def main():
    port = serial.Serial(sys.argv[1], baudrate=19200, timeout=0.5)
    led_series, max_power_W = read_driver_info(port)
    print(f"Driver series: {led_series}")
    print(f"Max power: {max_power_W} W")
    channel_count, channel_output_flag = read_channel_status(port)
    print(f"Channels: {channel_count}, status: 0x{channel_output_flag:02x}")
    max_load_voltage_V, min_load_voltage_V = read_load_voltage_range(port)
    print(f"Load voltage: min: {min_load_voltage_V} V, max: {max_load_voltage_V} V")
    max_current_mA = read_max_current_setting(port)
    min_current_mA = read_min_current_setting(port)
    print(f"Current: min: {min_current_mA} mA, max: {max_current_mA} mA")
    print(f"Firmware version: {read_firmware_version(port)}")
    print(f"Min dim ratio: {read_min_dim_ratio(port)}")
    print(f"Dim to off: {read_dim_to_off(port)}")
    currents_mA = read_current(port)
    print(f"Current: {currents_mA[-1]} mA")
    dimming_max_setting_mV, dimming_min_setting_mV = (
        read_lbr_dimming_voltage_setting_range(port)
    )
    print(
        f"Dimming voltage setting range: min: {dimming_min_setting_mV} mV, max: {dimming_max_setting_mV} mV"
    )
    light_off_mV, light_on_mV, dimming_min_mV, dimming_max_mV = (
        read_lbr_dimming_voltage_range(port)
    )
    print(f"Dimming off: {light_off_mV} mV, on: {light_on_mV} mV")
    print(f"Dimming voltage: min: {dimming_min_mV} mV, max: {dimming_max_mV} mV")

    currents_mA[-1] = 800
    write_lbr_level_current(port, currents_mA)
    # write_lbr_dimming_voltage_range(port, 100, 100, 100, 9500)
    # write_lbr_dimming_to_off(port, True)
    # write_lbr_min_dim_ratio(port, 1)


if __name__ == "__main__":
    main()
