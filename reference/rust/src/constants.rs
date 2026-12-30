// Literal values of the normative SHAKE256 domains; no C input.
pub const RC: [[u64; 2]; 16] = [
    [0xcab26712b1223857, 0x52cf70dd96cd3c07],
    [0x5b536fa99b0e76ec, 0x55a3e3e027b41324],
    [0xb657e57382c69161, 0x4480adfa3fde023c],
    [0xb37258bc16d8ddf1, 0x25c4b80d404a2c88],
    [0x62683d1214747bc1, 0x6a696e32d7bfe3a7],
    [0xc0cc3c91816f3d72, 0x0b5c39fe505bdfd4],
    [0xaa86befd07888133, 0x3507668f58feccf9],
    [0x776800d2687514a3, 0x9193e6c57fc5d659],
    [0x102a6da583eb9173, 0x3ef0f449f622c300],
    [0x3c19f564a70a046f, 0x7eeed671b9947029],
    [0x8de8a9f16082b6dc, 0x6353959d1da1d328],
    [0x1b17d4ffa5ba97e2, 0x117fc84a51a54852],
    [0xbde32af03a4a6516, 0x9922344ba7957fef],
    [0xb9abd67ed490138a, 0xf9da6c4aef5cdefa],
    [0x10f445b59f03ded6, 0x9e365bdd5b1b5316],
    [0xde43a64dcbd1505a, 0x4fdca47ea98dcff8],
];
pub const IV: [u8; 16] = [0x8d, 0x65, 0xb4, 0xd7, 0x91, 0x7d, 0x81, 0xbb, 0xd9, 0x80, 0x3c, 0x03, 0xa1, 0x16, 0x40, 0x43];
