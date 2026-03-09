import './Container.css'

interface ContainerProps {
  children: React.ReactNode
  className?: string
}

export const Container = ({ children, className = '' }: ContainerProps) => {
  return (
    <section className={`container ${className}`}>
      {children}
    </section>
  )
}

