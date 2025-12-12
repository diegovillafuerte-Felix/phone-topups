import { useState, useEffect } from 'react'
import axios from 'axios'
import { 
  Phone, 
  Smartphone, 
  CreditCard, 
  Check, 
  X, 
  Download, 
  Loader2,
  Wifi,
  Clock,
  Database,
  MessageSquare,
  RefreshCw,
  Copy,
  Link
} from 'lucide-react'

const API_URL = '/api'

// Carrier logos as SVG-like components
const CarrierLogos = {
  telcel: (
    <div className="w-12 h-12 rounded-full bg-[#0033A0] flex items-center justify-center text-white font-bold text-lg">
      T
    </div>
  ),
  att: (
    <div className="w-12 h-12 rounded-full bg-[#00A8E0] flex items-center justify-center text-white font-bold text-sm">
      AT&T
    </div>
  ),
  movistar: (
    <div className="w-12 h-12 rounded-full bg-[#019DF4] flex items-center justify-center text-white font-bold text-lg">
      M
    </div>
  ),
  unefon: (
    <div className="w-12 h-12 rounded-full bg-[#FF6B00] flex items-center justify-center text-white font-bold text-lg">
      U
    </div>
  ),
}

const CarrierColors = {
  telcel: 'from-[#0033A0] to-[#001a50]',
  att: 'from-[#00A8E0] to-[#005470]',
  movistar: 'from-[#019DF4] to-[#004e7a]',
  unefon: 'from-[#FF6B00] to-[#803500]',
}

function App() {
  const [carriers, setCarriers] = useState([])
  const [selectedCarrier, setSelectedCarrier] = useState(null)
  const [phoneNumber, setPhoneNumber] = useState('')
  const [selectedAmount, setSelectedAmount] = useState(null)
  const [selectedPackage, setSelectedPackage] = useState(null)
  const [isPackageMode, setIsPackageMode] = useState(false)
  const [transactions, setTransactions] = useState([])
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [loadingTransactions, setLoadingTransactions] = useState(true)
  const [paymentLinks, setPaymentLinks] = useState({})
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    fetchCarriers()
    fetchTransactions()
    fetchPaymentLinks()
  }, [])

  const fetchCarriers = async () => {
    try {
      const response = await axios.get(`${API_URL}/carriers`)
      setCarriers(response.data)
    } catch (error) {
      console.error('Error fetching carriers:', error)
    }
  }

  const fetchTransactions = async () => {
    setLoadingTransactions(true)
    try {
      const response = await axios.get(`${API_URL}/transactions`)
      setTransactions(response.data)
    } catch (error) {
      console.error('Error fetching transactions:', error)
    } finally {
      setLoadingTransactions(false)
    }
  }

  const fetchPaymentLinks = async () => {
    try {
      const response = await axios.get(`${API_URL}/payment-links`)
      setPaymentLinks(response.data)
    } catch (error) {
      console.error('Error fetching payment links:', error)
    }
  }

  const getCurrentPaymentLink = () => {
    const amount = selectedPackage?.display_amount || selectedAmount
    if (!amount) return null
    return paymentLinks[amount] || paymentLinks[Math.round(amount)] || null
  }

  const copyPaymentLink = async () => {
    const link = getCurrentPaymentLink()
    if (link) {
      await navigator.clipboard.writeText(link)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  const handleCarrierSelect = (carrier) => {
    setSelectedCarrier(carrier)
    setSelectedAmount(null)
    setSelectedPackage(null)
    setIsPackageMode(false)
    setResult(null)
  }

  const formatPhoneNumber = (value) => {
    const cleaned = value.replace(/\D/g, '')
    const limited = cleaned.slice(0, 10)
    
    if (limited.length <= 3) return limited
    if (limited.length <= 6) return `${limited.slice(0, 3)} ${limited.slice(3)}`
    return `${limited.slice(0, 3)} ${limited.slice(3, 6)} ${limited.slice(6)}`
  }

  const handlePhoneChange = (e) => {
    setPhoneNumber(formatPhoneNumber(e.target.value))
  }

  const handleTopup = async () => {
    if (!selectedCarrier || !phoneNumber || (!selectedAmount && !selectedPackage)) return
    
    setLoading(true)
    setResult(null)
    
    try {
      const response = await axios.post(`${API_URL}/topup`, {
        phone_number: phoneNumber.replace(/\s/g, ''),
        carrier: selectedCarrier.id,
        amount: selectedPackage ? selectedPackage.display_amount : selectedAmount,
        is_package: !!selectedPackage,
        package_name: selectedPackage ? selectedPackage.name : null
      })
      
      setResult(response.data)
      fetchTransactions()
      
      if (response.data.success) {
        // Reset form on success
        setTimeout(() => {
          setPhoneNumber('')
          setSelectedAmount(null)
          setSelectedPackage(null)
        }, 3000)
      }
    } catch (error) {
      setResult({
        success: false,
        message: error.response?.data?.detail || 'Error al procesar la recarga'
      })
    } finally {
      setLoading(false)
    }
  }

  const exportToExcel = () => {
    window.open(`${API_URL}/transactions/export`, '_blank')
  }

  const isFormValid = selectedCarrier && 
    phoneNumber.replace(/\s/g, '').length === 10 && 
    (selectedAmount || selectedPackage)

  return (
    <div className="min-h-screen py-8 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-10">
          <h1 className="text-4xl md:text-5xl font-extrabold text-slate-800 mb-3">
            Recargas México
          </h1>
          <p className="text-slate-500 text-lg">
            Recarga cualquier compañía en segundos
          </p>
        </div>

        {/* Main Card */}
        <div className="glass rounded-3xl p-6 md:p-8 mb-8">
          
          {/* Step 1: Select Carrier */}
          <div className="mb-8">
            <h2 className="text-slate-800 font-semibold text-lg mb-4 flex items-center gap-2">
              <span className="w-7 h-7 rounded-full bg-blue-500 text-white flex items-center justify-center text-sm">1</span>
              Selecciona tu compañía
            </h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {carriers.map((carrier) => (
                <button
                  key={carrier.id}
                  onClick={() => handleCarrierSelect(carrier)}
                  className={`carrier-card p-4 rounded-2xl text-center ${
                    selectedCarrier?.id === carrier.id
                      ? `bg-gradient-to-br ${CarrierColors[carrier.id]} ring-2 ring-slate-300 text-white`
                      : 'bg-slate-100 hover:bg-slate-200'
                  }`}
                >
                  <div className="flex justify-center mb-2">
                    {CarrierLogos[carrier.id]}
                  </div>
                  <span className={`font-medium ${selectedCarrier?.id === carrier.id ? 'text-white' : 'text-slate-700'}`}>{carrier.name}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Step 2: Phone Number */}
          {selectedCarrier && (
            <div className="mb-8 animate-fadeIn">
              <h2 className="text-slate-800 font-semibold text-lg mb-4 flex items-center gap-2">
                <span className="w-7 h-7 rounded-full bg-blue-500 text-white flex items-center justify-center text-sm">2</span>
                Número de teléfono
              </h2>
              <div className="relative">
                <div className="absolute left-4 top-1/2 -translate-y-1/2 flex items-center gap-2 text-slate-400">
                  <Phone size={20} />
                  <span className="text-sm">+52</span>
                </div>
                <input
                  type="text"
                  value={phoneNumber}
                  onChange={handlePhoneChange}
                  placeholder="555 123 4567"
                  className="w-full bg-slate-50 border border-slate-200 rounded-2xl py-4 pl-24 pr-4 text-slate-800 text-xl font-medium placeholder-slate-400 outline-none"
                />
                {phoneNumber.replace(/\s/g, '').length === 10 && (
                  <div className="absolute right-4 top-1/2 -translate-y-1/2">
                    <Check className="text-green-500" size={24} />
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Step 3: Amount/Package Selection */}
          {selectedCarrier && phoneNumber.replace(/\s/g, '').length === 10 && (
            <div className="mb-8 animate-fadeIn">
              <h2 className="text-slate-800 font-semibold text-lg mb-4 flex items-center gap-2">
                <span className="w-7 h-7 rounded-full bg-blue-500 text-white flex items-center justify-center text-sm">3</span>
                {selectedCarrier.has_packages ? 'Elige tu recarga' : 'Selecciona el monto'}
              </h2>
              
              {/* Toggle for Telcel */}
              {selectedCarrier.has_packages && (
                <div className="flex gap-2 mb-6">
                  <button
                    onClick={() => { setIsPackageMode(false); setSelectedPackage(null); }}
                    className={`flex-1 py-3 rounded-xl font-medium transition-all ${
                      !isPackageMode
                        ? 'bg-blue-500 text-white'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    <CreditCard className="inline mr-2" size={18} />
                    Tiempo Aire
                  </button>
                  <button
                    onClick={() => { setIsPackageMode(true); setSelectedAmount(null); }}
                    className={`flex-1 py-3 rounded-xl font-medium transition-all ${
                      isPackageMode
                        ? 'bg-blue-500 text-white'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    <Smartphone className="inline mr-2" size={18} />
                    Paquetes Amigo
                  </button>
                </div>
              )}

              {/* Regular amounts */}
              {!isPackageMode && (
                <div className="grid grid-cols-3 md:grid-cols-4 gap-3">
                  {selectedCarrier.amounts.map((amountObj) => (
                    <button
                      key={amountObj.display}
                      onClick={() => setSelectedAmount(amountObj.display)}
                      className={`amount-btn py-4 rounded-xl font-bold text-lg ${
                        selectedAmount === amountObj.display
                          ? `bg-gradient-to-br ${CarrierColors[selectedCarrier.id]} text-white`
                          : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                      }`}
                    >
                      ${amountObj.display}
                    </button>
                  ))}
                </div>
              )}

              {/* Packages for Telcel */}
              {isPackageMode && selectedCarrier.packages && (
                <div className="grid gap-4">
                  {selectedCarrier.packages.map((pkg) => (
                    <button
                      key={pkg.name}
                      onClick={() => setSelectedPackage(pkg)}
                      className={`package-card p-4 rounded-2xl text-left transition-all ${
                        selectedPackage?.name === pkg.name
                          ? `bg-gradient-to-br ${CarrierColors[selectedCarrier.id]} text-white`
                          : 'bg-slate-50 hover:bg-slate-100 border border-slate-200'
                      }`}
                    >
                      <div className="flex justify-between items-start">
                        <div>
                          <h3 className={`font-bold text-lg ${selectedPackage?.name === pkg.name ? 'text-white' : 'text-slate-800'}`}>${pkg.display_amount} MXN</h3>
                          <p className={`text-sm mt-1 ${selectedPackage?.name === pkg.name ? 'text-white/80' : 'text-slate-500'}`}>{pkg.description}</p>
                        </div>
                        <div className="text-right">
                          <div className={`flex items-center gap-1 ${selectedPackage?.name === pkg.name ? 'text-white/90' : 'text-blue-600'}`}>
                            <Clock size={14} />
                            <span className="text-sm">{pkg.days} días</span>
                          </div>
                          <div className={`flex items-center gap-1 mt-1 ${selectedPackage?.name === pkg.name ? 'text-white' : 'text-green-600'}`}>
                            <Database size={14} />
                            <span className="text-sm font-semibold">{pkg.data}</span>
                          </div>
                        </div>
                      </div>
                      <div className={`flex gap-4 mt-3 text-xs ${selectedPackage?.name === pkg.name ? 'text-white/70' : 'text-slate-400'}`}>
                        <span className="flex items-center gap-1">
                          <Phone size={12} /> Llamadas ilimitadas
                        </span>
                        <span className="flex items-center gap-1">
                          <MessageSquare size={12} /> SMS ilimitados
                        </span>
                        <span className="flex items-center gap-1">
                          <Wifi size={12} /> Redes Sociales
                        </span>
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Submit Button */}
          {isFormValid && (
            <div className="animate-fadeIn">
              <button
                onClick={handleTopup}
                disabled={loading}
                className={`w-full py-5 rounded-2xl font-bold text-xl transition-all ${
                  loading
                    ? 'bg-slate-300 cursor-not-allowed'
                    : `bg-gradient-to-r from-green-500 to-emerald-600 hover:from-green-400 hover:to-emerald-500 shadow-lg shadow-green-500/20`
                } text-white`}
              >
                {loading ? (
                  <span className="flex items-center justify-center gap-3">
                    <Loader2 className="animate-spin" size={24} />
                    Procesando...
                  </span>
                ) : (
                  <span className="flex items-center justify-center gap-2">
                    <CreditCard size={24} />
                    Recargar ${selectedPackage?.display_amount || selectedAmount} MXN
                  </span>
                )}
              </button>

              {/* Payment Link */}
              {getCurrentPaymentLink() && (
                <div className="mt-4 p-4 bg-slate-50 rounded-xl border border-slate-200">
                  <div className="flex items-center gap-2 mb-2">
                    <Link size={16} className="text-slate-500" />
                    <span className="text-sm font-medium text-slate-600">Link de pago</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <input
                      type="text"
                      value={getCurrentPaymentLink()}
                      readOnly
                      className="flex-1 bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-700 outline-none"
                    />
                    <button
                      onClick={copyPaymentLink}
                      className={`px-4 py-2 rounded-lg font-medium text-sm transition-all flex items-center gap-2 ${
                        copied 
                          ? 'bg-green-100 text-green-700' 
                          : 'bg-blue-500 text-white hover:bg-blue-600'
                      }`}
                    >
                      {copied ? (
                        <>
                          <Check size={16} />
                          Copiado
                        </>
                      ) : (
                        <>
                          <Copy size={16} />
                          Copiar
                        </>
                      )}
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Result Message */}
          {result && (
            <div className={`mt-6 p-4 rounded-2xl flex items-center gap-3 ${
              result.success 
                ? 'bg-green-50 border border-green-200' 
                : 'bg-red-50 border border-red-200'
            }`}>
              {result.success ? (
                <Check className="text-green-600 flex-shrink-0" size={24} />
              ) : (
                <X className="text-red-600 flex-shrink-0" size={24} />
              )}
              <p className={result.success ? 'text-green-700' : 'text-red-700'}>
                {result.message}
              </p>
            </div>
          )}
        </div>

        {/* Transaction History */}
        <div className="glass rounded-3xl p-6 md:p-8">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-slate-800 font-bold text-xl">Historial de Recargas</h2>
            <div className="flex gap-2">
              <button
                onClick={fetchTransactions}
                className="p-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-500 hover:text-slate-700 transition-all"
                title="Actualizar"
              >
                <RefreshCw size={20} className={loadingTransactions ? 'animate-spin' : ''} />
              </button>
              <button
                onClick={exportToExcel}
                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-green-100 text-green-700 hover:bg-green-200 transition-all font-medium"
              >
                <Download size={18} />
                Exportar Excel
              </button>
            </div>
          </div>

          {loadingTransactions ? (
            <div className="text-center py-12">
              <Loader2 className="animate-spin mx-auto text-blue-500" size={32} />
              <p className="text-slate-500 mt-2">Cargando transacciones...</p>
            </div>
          ) : transactions.length === 0 ? (
            <div className="text-center py-12">
              <Smartphone className="mx-auto text-slate-300 mb-4" size={48} />
              <p className="text-slate-500">No hay recargas aún</p>
              <p className="text-slate-400 text-sm">Tus transacciones aparecerán aquí</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-slate-200">
                    <th className="text-left py-3 px-2 text-slate-500 font-medium text-sm">Fecha</th>
                    <th className="text-left py-3 px-2 text-slate-500 font-medium text-sm">Teléfono</th>
                    <th className="text-left py-3 px-2 text-slate-500 font-medium text-sm">Compañía</th>
                    <th className="text-left py-3 px-2 text-slate-500 font-medium text-sm">Monto</th>
                    <th className="text-left py-3 px-2 text-slate-500 font-medium text-sm">Tipo</th>
                    <th className="text-left py-3 px-2 text-slate-500 font-medium text-sm">Estado</th>
                  </tr>
                </thead>
                <tbody>
                  {transactions.map((tx) => (
                    <tr key={tx.id} className="border-b border-slate-100 hover:bg-slate-50">
                      <td className="py-3 px-2 text-slate-600 text-sm">
                        {new Date(tx.created_at).toLocaleDateString('es-MX', {
                          day: '2-digit',
                          month: 'short',
                          hour: '2-digit',
                          minute: '2-digit'
                        })}
                      </td>
                      <td className="py-3 px-2 text-slate-800 font-mono">{tx.phone_number}</td>
                      <td className="py-3 px-2">
                        <span className={`px-2 py-1 rounded-lg text-xs font-medium bg-gradient-to-r ${CarrierColors[tx.carrier]} text-white`}>
                          {tx.carrier.charAt(0).toUpperCase() + tx.carrier.slice(1)}
                        </span>
                      </td>
                      <td className="py-3 px-2 text-slate-800 font-semibold">${tx.amount}</td>
                      <td className="py-3 px-2 text-slate-500 text-sm">
                        {tx.is_package ? tx.package_name : 'Tiempo Aire'}
                      </td>
                      <td className="py-3 px-2">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          tx.status === 'success' 
                            ? 'bg-green-100 text-green-700' 
                            : tx.status === 'pending'
                            ? 'bg-yellow-100 text-yellow-700'
                            : 'bg-red-100 text-red-700'
                        }`}>
                          {tx.status === 'success' ? 'Exitosa' : tx.status === 'pending' ? 'Pendiente' : 'Fallida'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="text-center mt-8 text-slate-400 text-sm">
          <p>Powered by Reloadly</p>
        </div>
      </div>
    </div>
  )
}

export default App
