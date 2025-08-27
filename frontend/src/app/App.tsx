import { Routes, Route } from 'react-router-dom';

import ProtectedRoute from '../components/ProtectedRoute';
import Navbar from '../components/Navbar';
// import Home from '../components/Home';
import Login from '../features/auth/components/Login';
import Signup from '../features/user/components/SignUp';
import AccountManagement from '../features/user/components/AccountManagement';
import ChatPage from '../features/chat/components/ChatPage'; 
import { ChatProvider } from '../features/chat/components/ChatProvider'; 
import Home from './Home';

function App() {
    return (
        <div>
            <Navbar />
            <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/login" element={<Login />} />
                <Route path="/signup" element={<Signup />} />
                <Route 
                    path="/account"
                    element={
                        <ProtectedRoute>
                            <AccountManagement />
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
                    path="/"
                    element={
                        <ProtectedRoute>
                            <ChatProvider>
                                <Home />
                            </ChatProvider>
                        </ProtectedRoute>
                    }
                />
            </Routes>   
        </div>
    );
}

export default App;