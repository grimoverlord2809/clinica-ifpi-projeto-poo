"""Testes unitários das regras de domínio, sem precisar do MySQL.

Em linguagem simples: estes testes criam objetos em memória (espécies,
animais, atendimentos) e conferem se os preços e bloqueios estão corretos.
Como não usam banco de dados, rodam rápido e em qualquer computador.

Uso:
    python -m unittest -v testes_modelos.py
"""

import unittest

from models.animal import Animal
from models.atendimento import Atendimento
from models.especie import Cao, Especie, Gato


class TestCalculoDeEspecies(unittest.TestCase):
    """Verifica o cálculo de preço de cada espécie (polimorfismo)."""

    def test_especie_generica(self):
        """Espécie genérica: consulta 80 + 2 procedimentos x 50 = 180."""
        especie = Especie("Ave", valor_consulta=80, valor_procedimento=50)
        self.assertEqual(especie.calcular_valor(2), 180)

    def test_cao_aplica_acrescimo_por_porte(self):
        """Cão: consulta (100) ganha 0%, 20% ou 50% conforme o porte.

        Procedimentos: 2 x 50 = 100. Totais esperados: 200, 220 e 250.
        """
        pequeno = Cao("Cao pequeno", 100, 50, porte="pequeno")
        medio = Cao("Cao medio", 100, 50, porte="medio")
        grande = Cao("Cao grande", 100, 50, porte="grande")

        self.assertEqual(pequeno.calcular_valor(2), 200)
        self.assertEqual(medio.calcular_valor(2), 220)
        self.assertEqual(grande.calcular_valor(2), 250)

    def test_gato_aplica_taxa_de_manejo(self):
        """Gato com manejo especial: 80 + 2x40 + taxa fixa 40 = 200.

        O texto "true" deve ser entendido como verdadeiro.
        """
        gato = Gato("Gato", 80, 40, manejo_especial="true")
        self.assertTrue(gato.manejo_especial)
        self.assertEqual(gato.calcular_valor(2), 200)

    def test_gato_nao_trata_false_como_true(self):
        """O texto "false" não pode virar True (pegadinha do bool() em Python)."""
        gato = Gato("Gato tranquilo", manejo_especial="false")
        self.assertFalse(gato.manejo_especial)


class TestAnimalEAtendimento(unittest.TestCase):
    """Verifica a criação de atendimentos a partir de um Animal."""

    def test_animal_cria_atendimento_com_valor_polimorfico(self):
        """O valor do atendimento vem da espécie do animal (cão grande = 250)."""
        especie = Cao("Cao", 100, 50, porte="grande")
        animal = Animal("Rex", "Maria", 5, especie=especie)

        atendimento = animal.realizar_atendimento(2)

        self.assertIsInstance(atendimento, Atendimento)
        self.assertEqual(atendimento.valor, 250)
        self.assertIn("Rex", atendimento.exibir_resumo())

    def test_atendimento_sem_especie_e_bloqueado(self):
        """Animal sem espécie não pode ser atendido (ValueError)."""
        animal = Animal("Sem especie", "Maria", 2)

        with self.assertRaisesRegex(ValueError, "nao possui especie"):
            animal.realizar_atendimento(1)

    def test_quantidade_invalida_e_bloqueada(self):
        """Quantidade de procedimentos zero ou negativa gera ValueError."""
        animal = Animal("Rex", "Maria", 5, especie=Especie("Cao"))

        with self.assertRaises(ValueError):
            animal.realizar_atendimento(0)
        with self.assertRaises(ValueError):
            animal.realizar_atendimento(-1)


# Permite rodar diretamente com "python testes_modelos.py".
if __name__ == "__main__":
    unittest.main()
