import unittest

from na_blockchain import BlockchainNA

MONTANTS_INVALIDES = [0, -50, float("nan"), float("inf"), float("-inf"), "50", None, True]
VALEURS_CHF_INVALIDES = [-1, float("nan"), float("inf"), "50", None, True]


class TestBlockchainNA(unittest.TestCase):
    def setUp(self):
        self.na = BlockchainNA(creator_address="Createur")
        self.na.mint_na("Alice", 1_000)
        self.na.create_block()

    def assert_transfert_refuse(self, *args):
        volume = self.na.total_volume_chf
        self.assertFalse(self.na.transfer(*args))
        self.assertEqual(self.na.pending_transactions, [])
        self.assertEqual(self.na.total_volume_chf, volume)

    def test_transfert_valide(self):
        self.assertTrue(self.na.transfer("Alice", "Bob", 100, 5.0))
        self.assertEqual(self.na.get_balance("Alice"), 900)
        self.assertEqual(self.na.get_balance("Bob"), 100)
        self.assertEqual(self.na.total_volume_chf, 5.0)

    def test_transfert_valeur_chf_nulle_autorise(self):
        self.assertTrue(self.na.transfer("Alice", "Bob", 100, 0))

    def test_transfert_montant_invalide_refuse(self):
        for montant in MONTANTS_INVALIDES:
            with self.subTest(montant=montant):
                self.na.pending_transactions = []
                self.assert_transfert_refuse("Voleur", "Alice", montant, 0)

    def test_transfert_valeur_chf_invalide_refuse(self):
        for valeur in VALEURS_CHF_INVALIDES:
            with self.subTest(valeur=valeur):
                self.na.pending_transactions = []
                self.na.total_volume_chf = 0.0
                self.assert_transfert_refuse("Alice", "Bob", 10, valeur)

    def test_na_brules_non_recuperables(self):
        self.assertTrue(self.na.transfer("Alice", "BURN_ADDRESS", 100, 0))
        self.na.create_block()
        self.assert_transfert_refuse("BURN_ADDRESS", "Voleur", 100, 0)
        self.assertEqual(self.na.get_balance("BURN_ADDRESS"), 100)

    def test_transfert_depuis_systeme_emission_refuse(self):
        self.assertTrue(self.na.transfer("Alice", "MINT_SYSTEM", 1_000, 0))
        self.na.mint_na("MINT_SYSTEM", 5_000)
        self.na.create_block()
        self.assert_transfert_refuse("MINT_SYSTEM", "Voleur", 1, 0)

    def test_emission_montant_invalide_refusee(self):
        for montant in MONTANTS_INVALIDES:
            with self.subTest(montant=montant):
                self.na.pending_transactions = []
                self.na.total_minted = 1_100
                self.assertFalse(self.na.mint_na("Alice", montant))
                self.assertEqual(self.na.pending_transactions, [])
                self.assertEqual(self.na.total_minted, 1_100)

    def test_decentralisation_brule_le_surplus_du_createur(self):
        self.assertTrue(self.na.transfer("Alice", "Bob", 1, 10_000))
        self.assertTrue(self.na.is_locked)
        self.assertEqual(self.na.get_balance("Createur"), 55)
        self.assertEqual(self.na.get_balance("BURN_ADDRESS"), 45)


if __name__ == "__main__":
    unittest.main()
