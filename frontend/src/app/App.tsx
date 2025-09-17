import { Routes, Route } from 'react-router-dom';

import { ChatProvider } from '../features/chat/components/ChatProvider'; 
import { APIKeyProvider } from '../features/apikeys/components/apikeyProvider';
import ProtectedRoute from '../components/ProtectedRoute';
import Navbar from '../components/Navbar';
// import Home from '../components/Home';
import Login from '../features/auth/components/Login';
import Signup from '../features/user/components/SignUp';
import AccountManagement from '../features/user/components/AccountManagement';
import ResetPassword from '../features/auth/components/ResetPassword';
import VerifyEmail from '../features/user/components/VerifyEmail';
import ChatPage from '../features/chat/components/ChatPage'; 
import APIKeyPage from '../features/apikeys/components/apikeyPage';
import Home from './Home';
import { UsageProvider } from '../features/usage/components/usageProvider';
import UsagePage from '../features/usage/components/usagePage';

function App() {
    return (
        <div>
            <Navbar />
            <Routes>
                <Route path="/login" element={<Login />} />
                <Route path="/signup" element={<Signup />} />
                <Route path="/verify-email" element={<VerifyEmail />} />
                <Route 
                    path="/account"
                    element={
                        <ProtectedRoute>
                            <AccountManagement />
                        </ProtectedRoute>
                    } 
                />
                
                <Route 
                    path='/usage'
                    element={
                        <ProtectedRoute>
                            <UsageProvider>
                                <UsagePage/>
                            </UsageProvider>
                        </ProtectedRoute>
                    }
                />

                <Route
                    path='/apikeys'
                    element={
                        <ProtectedRoute>
                            <APIKeyProvider>
                                <APIKeyPage/>
                            </APIKeyProvider>
                        </ProtectedRoute>
                    }
                />

                <Route 
                    path="/chat"
                    element={
                        <ProtectedRoute>
                            <ChatProvider>
                                <ChatPage />
                            </ChatProvider>
                        </ProtectedRoute>
                    }
                />
                <Route
                    path="/chat/:conversationId"
                    element={
                        <ProtectedRoute>
                            <ChatProvider>
                                <ChatPage />
                            </ChatProvider>
                        </ProtectedRoute>
                    }
                />
                <Route 
                    path="/"
                    element={
                        <ProtectedRoute>
                            <ChatProvider>
                                <Home />
                            </ChatProvider>
                        </ProtectedRoute>
                    }
                />
                <Route path="/reset-password" element={<ResetPassword />} />
            </Routes>   
        </div>
    );
}

export default App;