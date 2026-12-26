"""The schemes other than CKKS: BFV and BGV (integers), FHEW and TFHE (bits), and a CKKS computation by two parties."""

import itertools

import numpy as np
import pytest

import any_openfhe as fhe

FEATURES = (fhe.PKESchemeFeature.PKE, fhe.PKESchemeFeature.KEYSWITCH, fhe.PKESchemeFeature.LEVELEDSHE)
T = 65537


@pytest.mark.parametrize("scheme", ["BFV", "BGV"])
def test_integers(scheme):
    params = {"BFV": fhe.CCParamsBFVRNS, "BGV": fhe.CCParamsBGVRNS}[scheme]()
    params.SetPlaintextModulus(T)
    params.SetMultiplicativeDepth(2)
    cc = fhe.GenCryptoContext(params)
    for feature in FEATURES:
        cc.Enable(feature)
    keys = cc.KeyGen()
    cc.EvalMultKeyGen(keys.secretKey)
    cc.EvalRotateKeyGen(keys.secretKey, [1])

    x, y = np.array([1, -2, 3, 40, 0, 6, -7, 8]), np.array([5, 5, -5, 6, 9, 1, 100, 2])
    a, b = (cc.Encrypt(keys.publicKey, cc.MakePackedPlaintext(v.tolist())) for v in (x, y))

    def decrypt(ciphertext, length=len(x)):
        plaintext = cc.Decrypt(ciphertext, keys.secretKey)
        plaintext.SetLength(length)
        return plaintext.GetPackedValue()

    assert decrypt(cc.EvalAdd(a, b)) == (x + y).tolist()
    assert decrypt(cc.EvalMult(cc.EvalMult(a, b), a)) == (x * y * x).tolist()  # exact, unlike CKKS
    assert decrypt(cc.EvalRotate(a, 1), len(x) - 1) == x[1:].tolist()


@pytest.mark.parametrize("method", ["AP", "GINX", "LMKCDEY"])  # FHEW, TFHE and Lee et al.
def test_gates_on_encrypted_bits(method):
    cc = fhe.BinFHEContext()
    cc.GenerateBinFHEContext(fhe.BINFHE_PARAMSET.TOY, getattr(fhe.BINFHE_METHOD, method))  # small: fast, not secure
    key = cc.KeyGen()
    cc.BTKeyGen(key)
    gates = {"AND": lambda a, b: a & b, "OR": lambda a, b: a | b, "NAND": lambda a, b: 1 - (a & b),
             "XOR": lambda a, b: a ^ b}
    for (name, expected), a, b in itertools.product(gates.items(), (0, 1), (0, 1)):
        result = cc.EvalBinGate(getattr(fhe.BINGATE, name), cc.Encrypt(key, a), cc.Encrypt(key, b))
        assert cc.Decrypt(key, result) == expected(a, b), (name, a, b)


def test_two_parties_decrypt_together():
    params = fhe.CCParamsCKKSRNS()
    params.SetMultiplicativeDepth(1)
    params.SetScalingModSize(50)
    params.SetBatchSize(8)
    cc = fhe.GenCryptoContext(params)
    for feature in (*FEATURES, fhe.PKESchemeFeature.ADVANCEDSHE, fhe.PKESchemeFeature.MULTIPARTY):
        cc.Enable(feature)
    first = cc.KeyGen()
    second = cc.MultipartyKeyGen(first.publicKey)  # the public key of both
    x, y = [0.25, 0.5, -1.0, 2.0], [1.0, -0.5, 3.0, 0.75]
    a, b = (cc.Encrypt(second.publicKey, cc.MakeCKKSPackedPlaintext(v)) for v in (x, y))
    total = cc.EvalAdd(a, b)
    shares = cc.MultipartyDecryptLead([total], first.secretKey) + cc.MultipartyDecryptMain([total], second.secretKey)
    result = cc.MultipartyDecryptFusion(shares)
    result.SetLength(len(x))
    np.testing.assert_allclose(result.GetRealPackedValue(), np.add(x, y), atol=1e-6)
