
import { useState } from 'react'
import {
    Brain,
    ShoppingBag,
    Palette,
    Monitor,
    Save,
    Info,
} from 'lucide-react'

import './SettingsPage.css'

export default function SettingsPage() {
    const [settings, setSettings] = useState({
        aiModel: 'qwen3.5:9b',
        temperature: '0.7',
        currency: 'INR',
        language: 'English',
        darkMode: true,
        notifications: true,
    })

    const updateSetting = (key: string, value: string | boolean) => {
        setSettings((current) => ({
            ...current,
            [key]: value,
        }))
    }

    const handleSave = () => {
        // Settings persistence will be implemented later.
        alert('Demo: Settings saved for this session.')
    }

    return (
        <div className="page-container settings-page">
            <div className="page-heading">
                <div>
                    <h2>Settings</h2>
                    <p>Configure your Shopping Buddy experience</p>
                </div>

                <button className="settings-save-button" onClick={handleSave}>
                    <Save size={13} />
                    Save Changes
                </button>
            </div>

            {/* AI Configuration */}

            <section className="settings-section">
                <div className="settings-section-heading">
                    <div className="settings-section-icon ai">
                        <Brain size={17} />
                    </div>

                    <div>
                        <h3>AI Configuration</h3>
                        <p>Configure your local AI assistant</p>
                    </div>
                </div>

                <div className="settings-fields">
                    <div className="settings-field">
                        <label>AI Model</label>

                        <select
                            value={settings.aiModel}
                            onChange={(e) => updateSetting('aiModel', e.target.value)}
                        >
                            <option value="qwen3.5:9b">Qwen 3.5 9B</option>
                            <option value="llama3.1:8b">Llama 3.1 8B</option>
                            <option value="gemma3:4b">Gemma 3 4B</option>
                        </select>

                        <small>Select the model used for product analysis.</small>
                    </div>

                    <div className="settings-field">
                        <label>Temperature</label>

                        <select
                            value={settings.temperature}
                            onChange={(e) => updateSetting('temperature', e.target.value)}
                        >
                            <option value="0.3">0.3 - Focused</option>
                            <option value="0.5">0.5 - Balanced</option>
                            <option value="0.7">0.7 - Creative</option>
                            <option value="1.0">1.0 - Experimental</option>
                        </select>

                        <small>Controls the creativity of AI responses.</small>
                    </div>
                </div>
            </section>

            {/* Shopping Preferences */}

            <section className="settings-section">
                <div className="settings-section-heading">
                    <div className="settings-section-icon shopping">
                        <ShoppingBag size={17} />
                    </div>

                    <div>
                        <h3>Shopping Preferences</h3>
                        <p>Customize your shopping experience</p>
                    </div>
                </div>

                <div className="settings-fields">
                    <div className="settings-field">
                        <label>Currency</label>

                        <select
                            value={settings.currency}
                            onChange={(e) => updateSetting('currency', e.target.value)}
                        >
                            <option value="INR">INR - Indian Rupee (₹)</option>
                            <option value="USD">USD - US Dollar ($)</option>
                            <option value="EUR">EUR - Euro (€)</option>
                        </select>
                    </div>

                    <div className="settings-field">
                        <label>Preferred Language</label>

                        <select
                            value={settings.language}
                            onChange={(e) => updateSetting('language', e.target.value)}
                        >
                            <option value="English">English</option>
                            <option value="Bengali">Bengali</option>
                            <option value="Hindi">Hindi</option>
                        </select>
                    </div>
                </div>
            </section>

            {/* Appearance */}

            <section className="settings-section">
                <div className="settings-section-heading">
                    <div className="settings-section-icon appearance">
                        <Palette size={17} />
                    </div>

                    <div>
                        <h3>Appearance & Notifications</h3>
                        <p>Manage application appearance and alerts</p>
                    </div>
                </div>

                <div className="settings-toggle-list">
                    <div className="settings-toggle-row">
                        <div>
                            <strong>Dark Mode</strong>
                            <small>Use the dark application interface.</small>
                        </div>

                        <button
                            className={`settings-toggle ${settings.darkMode ? 'active' : ''}`}
                            onClick={() => updateSetting('darkMode', !settings.darkMode)}
                            role="switch"
                            aria-checked={settings.darkMode}
                            aria-label="Toggle dark mode"
                        >
                            <span />
                        </button>
                    </div>

                    <div className="settings-toggle-row">
                        <div>
                            <strong>Notifications</strong>
                            <small>Receive application notifications.</small>
                        </div>

                        <button
                            className={`settings-toggle ${settings.notifications ? 'active' : ''}`}
                            onClick={() =>
                                updateSetting('notifications', !settings.notifications)
                            }
                            role="switch"
                            aria-checked={settings.notifications}
                            aria-label="Toggle notifications"
                        >
                            <span />
                        </button>
                    </div>
                </div>
            </section>

            {/* Application Information */}

            <section className="settings-section">
                <div className="settings-section-heading">
                    <div className="settings-section-icon about">
                        <Info size={17} />
                    </div>

                    <div>
                        <h3>About Shopping Buddy</h3>
                        <p>Application information</p>
                    </div>
                </div>

                <div className="settings-about">
                    <div className="settings-about-logo">
                        <Monitor size={20} />
                    </div>

                    <div>
                        <strong>Shopping Buddy</strong>
                        <span>Version 1.0.0 · Development Build</span>
                    </div>

                    <span className="settings-demo-badge">DEMO</span>
                </div>
            </section>
        </div>
    )
}
