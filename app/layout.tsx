import type React from "react"
// Updated metadata for Financial Risk Simulator
import type { Metadata } from "next"
import { Geist, Geist_Mono } from "next/font/google"
import "./globals.css"

const _geist = Geist({ subsets: ["latin"] })
const _geistMono = Geist_Mono({ subsets: ["latin"] })

export const metadata: Metadata = {
  title: "Simulador de Riesgo Financiero - Análisis de Monte Carlo",
  description:
    "Simula movimientos de precios de activos usando métodos de Monte Carlo para analizar riesgo financiero y calcular Valor en Riesgo (VaR)",
  generator: "v0.app",
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="es">
      <body className={`font-sans antialiased`}>{children}</body>
    </html>
  )
}
