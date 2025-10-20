import crcmod.predefined

class Crc16:
    # Use a commonly available CRC-16 (CCITT variant)
    CCITT = 'crc-ccitt-false'

class Calculator:
    def __init__(self, type_name, optimized=True):
        try:
            self._func = crcmod.predefined.mkCrcFun(type_name)
        except Exception:
            # fallback to CCITT if unknown
            self._func = crcmod.predefined.mkCrcFun(Crc16.CCITT)

    def checksum(self, data: bytes) -> int:
        if not isinstance(data, (bytes, bytearray)):
            data = bytes(data)
        return self._func(data)
