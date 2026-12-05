import { Component } from 'react'
export default class ErrorBoundary extends Component {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  componentDidCatch(error, info) { console.error('Page error', error, info) }
  render() { if(this.state.failed)return <section className="staff-panel" role="alert"><h1>Что-то пошло не так</h1><p>Обновите страницу или вернитесь на главную.</p><a href="/">На главную</a></section>;return this.props.children }
}
