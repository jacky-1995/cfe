def bit_str_from_int(value, per_len=8, switch: bool = False):
    '''switch: change high and low bytes'''
    result = ''
    if value != None:
        if isinstance(value, int):
            value = (value, )
        else:
            if len(value) % 2 == 0:
                if switch:
                    value = switch_bytes(value)
        for val in value:
            result += bin(val)[2:].rjust(per_len, '0')
    return result


def int_to_0xXX(val):
    return "0x{:02X}".format(val)


def s16_to_u16(val: int):
    return val & 0xffff


def u16_to_s16(val: int):
    return val if val < 0x8000 else val - 0x10000


def switch_bytes(input: tuple or list) -> list:
    if len(input) % 2 == 0:
        i = 0
        output = []
        while i < len(input):
            output.append(input[i + 1])
            output.append(input[i])
            i += 2
        return output
    return input


def switch_word(input: bytes, offset=0):
    tmp = input[offset + 2:]
    tmp += input[offset:2]
    return tmp


def get_bit(val: int, bit: int):
    return (val >> bit) & 0x1


def set_bit(val: int, bit: int):
    val |= 1 << bit
    return val


def clear_bit(val: int, bit: int):
    val &= ~(1 << bit)
    return val


def get_bits(val: int, start_bit: int, count: int):
    mask = 0
    for i in range(count):
        mask += 1 << i
    return (val >> start_bit) & mask


def set_bits(target: int, start_bit: int, count: int, val: int):
    mask = 0
    for i in range(count):
        mask += 1 << (start_bit + i)
    target &= ~mask
    target += (val << start_bit) & mask
    return target


def get_hh_mm_from_int(val):
    str_val = "{:04d}".format(val)
    return (int(str_val[0:2]), int(str_val[2:4]))


def get_int_from_hh_mm(hh, mm):
    str_val = "{:02d}{:02d}".format(hh, mm)
    return int(str_val)


if __name__ == "__main__":
    print(get_hh_mm_from_int(0))
    print(get_hh_mm_from_int(1))
    print(get_hh_mm_from_int(2359))
    print(get_int_from_hh_mm(0, 1))
    print(get_int_from_hh_mm(23, 59))
