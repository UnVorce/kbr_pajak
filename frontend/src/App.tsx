import { QueryClientProvider } from '@tanstack/react-query'
import { queryClient } from './api/hooks'
import { AppShell } from './components/Layout'
import { Step1Assessment } from './components/Step1Assessment'
import { Step2Schemes, Step3Compliance, Step4CBR, Step5Coretax, Step6Provenance } from './components/Steps2To6'
import { AppProvider, useApp } from './state'

function StepRouter() {
  const { step } = useApp()
  switch (step) {
    case 1: return <Step1Assessment />
    case 2: return <Step2Schemes />
    case 3: return <Step3Compliance />
    case 4: return <Step4CBR />
    case 5: return <Step5Coretax />
    case 6: return <Step6Provenance />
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
