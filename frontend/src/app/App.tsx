import { Routes, Route } from 'react-router-dom';

import ProtectedRoute from '../components/ProtectedRoute';
import Navbar from '../components/Navbar';
import Home from '../components/Home';
import Login from '../features/auth/components/Login';
import Signup from '../features/user/components/SignUp';
import AccountManagement from '../features/user/components/AccountManagement';
import ResetPassword from '../features/auth/components/ResetPassword';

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
                <Route path='/reset-password' element={<ResetPassword />} />
            </Routes>
        </div>
    );
}

export default App;