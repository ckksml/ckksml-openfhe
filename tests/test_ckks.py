"""The installed wheel loads, reports the pinned version, and computes on CKKS ciphertexts."""

import numpy as np

import ckksml_openfhe as fhe


def _context(depth=2):
    params = fhe.CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(depth)
    params.SetScalingModSize(50)
    params.SetBatchSize(8)
    cc = fhe.GenCryptoContext(params)
    for feature in (fhe.PKESchemeFeature.PKE, fhe.PKESchemeFeature.KEYSWITCH, fhe.PKESchemeFeature.LEVELEDSHE):
        cc.Enable(feature)
    return cc


def test_version_matches_the_pin():
    lines = _versions().read_text(encoding="utf-8").splitlines()
    pins = dict(line.split("=", 1) for line in lines if line.startswith("OPENFHE_"))
    assert fhe.__version__ == pins["OPENFHE_PYTHON_TAG"].lstrip("v")


def _versions():
    import pathlib

    for parent in pathlib.Path(__file__).resolve().parents:
        if (parent / "versions.env").exists():
            return parent / "versions.env"
    raise FileNotFoundError("versions.env")


def test_encrypt_multiply_rotate_decrypt():
    cc = _context()
    keys = cc.KeyGen()
    cc.EvalMultKeyGen(keys.secretKey)
    cc.EvalRotateKeyGen(keys.secretKey, [1])
    x = [0.25, 0.5, -1.0, 2.0, 1.5, -0.75, 0.0, 3.0]
    ct = cc.Encrypt(keys.publicKey, cc.MakeCKKSPackedPlaintext(x))

    square = cc.Decrypt(cc.EvalMult(ct, ct), keys.secretKey)
    square.SetLength(len(x))
    np.testing.assert_allclose(square.GetRealPackedValue(), np.square(x), atol=1e-6)

    rotated = cc.Decrypt(cc.EvalRotate(ct, 1), keys.secretKey)
    rotated.SetLength(len(x))
    np.testing.assert_allclose(rotated.GetRealPackedValue(), np.roll(x, -1), atol=1e-6)


def test_serialization_round_trip(tmp_path):
    cc = _context()
    keys = cc.KeyGen()
    ct = cc.Encrypt(keys.publicKey, cc.MakeCKKSPackedPlaintext([1.0, 2.0]))
    path = str(tmp_path / "ct.bin")
    assert fhe.SerializeToFile(path, ct, fhe.BINARY)
    out = fhe.DeserializeCiphertext(path, fhe.BINARY)
    loaded, ok = out if isinstance(out, tuple) else (out, True)
    assert ok
    pt = cc.Decrypt(loaded, keys.secretKey)
    pt.SetLength(2)
    np.testing.assert_allclose(pt.GetRealPackedValue(), [1.0, 2.0], atol=1e-6)
