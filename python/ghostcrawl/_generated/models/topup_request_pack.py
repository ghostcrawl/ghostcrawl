from enum import Enum

class TopupRequest_pack(str, Enum):
    Onek = "1k",
    Sixk = "6k",
    TwoTwok = "22k",
    FiveZerok = "50k",
    OneFiveZerok = "150k",
    FourZeroZerok = "400k",

