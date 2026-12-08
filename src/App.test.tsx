import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { afterEach, describe, expect, it } from 'vitest'
import App from './App'

function LocationProbe() {
  return <output data-testid="location">{useLocation().pathname}</output>
}

describe('sidebar navigation', () => {
  afterEach(cleanup)

  it('changes the URL and page heading for every sidebar item', async () => {
    const user = userEvent.setup()
    const items = [
      ['Map Explorer', '/map'],
      ['Detections', '/detections'],
      ['Alerts & Review', '/alerts'],
      ['Scenes', '/scenes'],
      ['Analytics', '/analytics'],
      ['Data Sources', '/data-sources'],
      ['Settings', '/settings'],
    ]

    for (const [label, path] of items) {
      cleanup()
      render(
        <MemoryRouter initialEntries={['/overview']}>
          <App />
          <LocationProbe />
        </MemoryRouter>,
      )
      await user.click(screen.getByRole('link', { name: label }))
      expect(screen.getByRole('heading', { name: label })).toBeInTheDocument()
      expect(screen.getByTestId('location')).toHaveTextContent(path)
    }
  })
})

describe('overview controls', () => {
  afterEach(cleanup)

  it('dismisses the human review notice', async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter initialEntries={['/overview']}>
        <App />
      </MemoryRouter>,
    )

    await user.click(screen.getByRole('button', { name: 'Dismiss notice' }))
    expect(screen.queryByText(/Human review required/)).not.toBeInTheDocument()
  })

  it('clears the detection search when filters are cleared', async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter initialEntries={['/overview']}>
        <App />
      </MemoryRouter>,
    )

    const search = screen.getByPlaceholderText('Search detections...')
    await user.type(search, 'SAR-2048')
    await user.click(screen.getByRole('button', { name: /Filter/ }))
    await user.click(screen.getByRole('button', { name: 'Clear filters' }))
    expect(search).toHaveValue('')
    expect(screen.getByText('SAR-2048')).toBeInTheDocument()
  })

  it('opens movement details from a map vessel', async () => {
    const user = userEvent.setup()
    render(
      <MemoryRouter initialEntries={['/overview']}>
        <App />
      </MemoryRouter>,
    )

    await user.click(screen.getByRole('button', { name: 'SAR-2048, east projected course' }))
    expect(screen.getByText('Movement & projected course')).toBeInTheDocument()
    expect(screen.getByText('12.4 kn')).toBeInTheDocument()
    expect(screen.getByText(/confirmed destination requires/)).toBeInTheDocument()
  })
})
