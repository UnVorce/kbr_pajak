import { QueryClientProvider } from '@tanstack/react-query'
import { queryClient } from './api/hooks'
import { AppShell, GATED_STEPS, NeedProfile } from './components/Layout'
import { Step1Assessment } from './components/Step1Assessment'
import { Step2Schemes, Step3Compliance, Step4CBR, Step5Coretax } from './components/Steps2To6'
import { AppProvider, useApp } from './state'

function StepRouter() {
  const { step, ready } = useApp()
  if (step === 1) return <Step1Assessment />
  // Gerbang tipis: hanya halaman yang hasilnya bergantung pada profil (Langkah 2-3) yang meminta Langkah 1 selesai.
  // Langkah 4 tidak butuh profil; Langkah 5 menangani sendiri bagian yang butuh profil.
  if (!ready && GATED_STEPS.includes(step)) return <NeedProfile />
  switch (step) {
    case 2: return <Step2Schemes />
    case 3: return <Step3Compliance />
    case 4: return <Step4CBR />
    case 5: return <Step5Coretax />
    default: return <Step1Assessment />
  }
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppProvider>
        <AppShell>
          <StepRouter />
        </AppShell>
      </AppProvider>
    </QueryClientProvider>
  )
}
