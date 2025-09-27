import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './contexts/AuthContext';
import ProtectedRoute from './components/auth/ProtectedRoute';
import StaffRoute from './components/auth/StaffRoute';
import Layout from './components/layout/Layout';
import Dashboard from './components/dashboard/Dashboard';
import BookingFlow from './components/booking/BookingFlow';
import BookingList from './components/booking/BookingList';
import BookingDetail from './components/booking/BookingDetail';
import StaffDashboard from './components/staff/StaffDashboard';
import StaffLogin from './components/staff/StaffLogin';
import ErrorBoundary from './components/common/ErrorBoundary';
import './App.css';

// Create a client for React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <Router>
            <div className="App">
              <Routes>
                <Route
                  path="/"
                  element={
                    <ProtectedRoute>
                      <Layout>
                        <Dashboard />
                      </Layout>
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/dashboard"
                  element={
                    <ProtectedRoute>
                      <Layout>
                        <Dashboard />
                      </Layout>
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/booking"
                  element={
                    <ProtectedRoute>
                      <Layout>
                        <BookingFlow />
                      </Layout>
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/bookings"
                  element={
                    <ProtectedRoute>
                      <Layout>
                        <BookingList />
                      </Layout>
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/bookings/:id"
                  element={
                    <ProtectedRoute>
                      <Layout>
                        <BookingDetail />
                      </Layout>
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/staff/dashboard"
                  element={
                    <StaffRoute>
                      <Layout>
                        <StaffDashboard />
                      </Layout>
                    </StaffRoute>
                  }
                />
                <Route
                  path="/staff/login"
                  element={<StaffLogin />}
                />
                {/* Add more routes here as needed */}
              </Routes>
            </div>
          </Router>
        </AuthProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  );
}

export default App;
