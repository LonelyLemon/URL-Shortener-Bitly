import { Routes, Route } from 'react-router-dom';

import ProtectedRoute from '../components/ProtectedRoute';
import Navbar from '../components/Navbar';
import Login from '../features/auth/components/Login';
import Signup from '../features/user/components/SignUp';
import AccountManagement from '../features/user/components/AccountManagement';

function App() {
    return (
        <div>
            <Navbar />
            <Routes>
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
            </Routes>   
        </div>
    );
}

export default App;