"""Testes numéricos e de separação entre ajuste e teste temporal."""

import unittest

import numpy as np
from scipy.integrate import solve_ivp

from analise import CORTE, N, ler_dados, perfil
from sir import Inicio, ajustar, simular, tamanho_final


class TesteDinamica(unittest.TestCase):
    def test_conservacao_e_monotonicidade(self):
        for m in (0, 160, 250, 300):
            with self.subTest(m=m):
                t, s, i, r = simular(Inicio(N, 3, m), 1.7, 0.45, 50).T
                np.testing.assert_allclose(s+i+r, N, atol=1e-10, rtol=0)
                self.assertTrue(np.min([s, i, r]) >= -1e-9)
                self.assertTrue(np.all(np.diff(s) <= 0))
                self.assertTrue(np.all(np.diff(r) >= -1e-9))
                self.assertEqual(t[-1], 50)

    def test_sem_transmissao(self):
        inicio = Inicio(100, 10, 5)
        t, s, i, _ = simular(inicio, 0, 0.4, 12).T
        np.testing.assert_allclose(s, 85)
        np.testing.assert_allclose(i, 10*np.exp(-0.4*t), rtol=1e-8)
        self.assertEqual(tamanho_final(inicio, 0, 0.4), 10)

    def test_comparacao_com_integrador_independente(self):
        # Compara com um sistema de três variáveis e passo adaptativo.
        beta, gama = 1.7, 0.45
        def sistema(t, y):
            s, i, r = y
            return [-beta*i*s/N, (beta*s/N-gama)*i, gama*i]

        for m in (0, 250):
            inicio = Inicio(N, 3, m)
            sol = simular(inicio, beta, gama, 13)
            ref = solve_ivp(sistema, [0, 13], [inicio.s, 3, m], method="DOP853",
                            t_eval=sol[:, 0], rtol=1e-11, atol=1e-12)
            self.assertTrue(ref.success)
            np.testing.assert_allclose(sol[:, 1:], ref.y.T, atol=1e-4, rtol=0)

    def test_total_exclui_removidos_iniciais(self):
        for m in (0, 160, 250):
            inicio = Inicio(N, 3, m)
            _, s, i, r = simular(inicio, 1.7, 0.45, 150)[-1]
            self.assertLess(i, 1e-8)
            total = tamanho_final(inicio, 1.7, 0.45)
            self.assertAlmostEqual(total, r-m, places=4)
            self.assertAlmostEqual(total, inicio.s + 3 - s, places=4)

    def test_entradas_impossiveis(self):
        with self.assertRaises(ValueError):
            Inicio(50, 10, 41)
        with self.assertRaises(ValueError):
            simular(Inicio(100, 1), -1, 0.3, 15)
        with self.assertRaises(ValueError):
            ajustar(Inicio(100, 1), [1, 2, np.nan])
        with self.assertRaises(ValueError):
            tamanho_final(Inicio(100, 1), 1.0, 0)


class TesteAnalise(unittest.TestCase):
    def setUp(self):
        self.datas, self.y = ler_dados()

    def test_resultados_do_artigo(self):
        self.assertEqual(sum(self.y), 1559)
        base, alternativo = perfil(self.datas, self.y, 14, [0, 250])
        self.assertEqual(base.data_pico.isoformat(), "1978-01-27")
        self.assertAlmostEqual(base.rmse_ajuste, 16.6355, places=3)
        self.assertAlmostEqual(base.total_modelo, 744.419, places=2)
        self.assertAlmostEqual(alternativo.total_modelo, 511.037, places=2)
        self.assertIsNone(base.rmse_teste)
        for ajuste in (base, alternativo):
            padrao = ajuste.curva(3, 13, 20)[:, 2]
            refinada = ajuste.curva(3, 13, 40)[::2, 2]
            self.assertLess(max(abs(padrao-refinada)), 0.0001)

    def test_futuro_nao_altera_ajuste(self):
        alterada = self.y.copy()
        alterada[CORTE:] = 0
        original = perfil(self.datas, self.y, CORTE, [0, 160])
        modificado = perfil(self.datas, alterada, CORTE, [0, 160])
        for a, b in zip(original, modificado):
            self.assertEqual((a.beta, a.gama, a.rmse_ajuste), (b.beta, b.gama, b.rmse_ajuste))
            self.assertNotEqual(a.rmse_teste, b.rmse_teste)
        self.assertLess(original[1].rmse_ajuste, original[0].rmse_ajuste)
        self.assertGreater(original[1].rmse_teste, original[0].rmse_teste)

    def test_recupera_parametros_sinteticos(self):
        inicio = Inicio(500, 4)
        y = simular(inicio, 1.4, 0.4, 12)[::20, 2]
        b, g, erro = ajustar(inicio, y)
        self.assertAlmostEqual(b, 1.4, places=5)
        self.assertAlmostEqual(g, 0.4, places=5)
        self.assertLess(erro, 1e-5)


if __name__ == "__main__":
    unittest.main()
