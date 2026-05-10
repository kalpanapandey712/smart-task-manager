content = '''{% extends "base.html" %}

{% block title %}Home{% endblock %}

{% block content %}
<div class="row min-vh-100 align-items-center">
    <div class="col-lg-6 mb-4">
        <div class="hero-section">
            <h1 class="display-4 fw-bold mb-4">
                Smart Task Management System
            </h1>
            <p class="lead mb-4">
                Organize your tasks efficiently with real-time updates, analytics, and powerful features.
            </p>
            <div class="feature-list mb-4">
                <div class="row">
                    <div class="col-md-6">
                        <ul class="list-unstyled">
                            <li class="mb-2">
                                <i class="fas fa-check-circle text-success me-2"></i>
                                Real-time Updates
                            </li>
                            <li class="mb-2">
                                <i class="fas fa-check-circle text-success me-2"></i>
                                Advanced Analytics
                            </li>
                            <li class="mb-2">
                                <i class="fas fa-check-circle text-success me-2"></i>
                                REST API
                            </li>
                        </ul>
                    </div>
                    <div class="col-md-6">
                        <ul class="list-unstyled">
                            <li class="mb-2">
                                <i class="fas fa-check-circle text-success me-2"></i>
                                Secure Authentication
                            </li>
                            <li class="mb-2">
                                <i class="fas fa-check-circle text-success me-2"></i>
                                Responsive Design
                            </li>
                            <li class="mb-2">
                                <i class="fas fa-check-circle text-success me-2"></i>
                                PostgreSQL Database
                            </li>
                        </ul>
                    </div>
                </div>
            </div>
            {% if not current_user.is_authenticated %}
                <div class="d-grid gap-3 d-md-flex justify-content-md-start">
                    <a href="{{ url_for('auth.register') }}" class="btn btn-primary btn-lg px-4 me-md-2">
                        Get Started
                        <i class="fas fa-arrow-right ms-2"></i>
                    </a>
                    <a href="{{ url_for('auth.login') }}" class="btn btn-outline-secondary btn-lg px-4">
                        Login
                    </a>
                </div>
            {% else %}
                <div class="d-grid gap-3 d-md-flex justify-content-md-start">
                    <a href="{{ url_for('main.dashboard') }}" class="btn btn-primary btn-lg px-4">
                        Go to Dashboard
                        <i class="fas fa-tachometer-alt ms-2"></i>
                    </a>
                </div>
            {% endif %}
        </div>
    </div>
    <div class="col-lg-6">
        <div class="card shadow-lg border-0">
            <div class="card-body p-4">
                <h3 class="card-title text-center mb-4">Features Overview</h3>
                <div class="row">
                    <div class="col-6 mb-3">
                        <div class="text-center">
                            <i class="fas fa-chart-line fa-3x text-primary mb-2"></i>
                            <h6>Analytics Dashboard</h6>
                            <small class="text-muted">Track your progress</small>
                        </div>
                    </div>
                    <div class="col-6 mb-3">
                        <div class="text-center">
                            <i class="fas fa-bolt fa-3x text-warning mb-2"></i>
                            <h6>Real-time Updates</h6>
                            <small class="text-muted">Instant notifications</small>
                        </div>
                    </div>
                    <div class="col-6 mb-3">
                        <div class="text-center">
                            <i class="fas fa-database fa-3x text-success mb-2"></i>
                            <h6>PostgreSQL</h6>
                            <small class="text-muted">Secure storage</small>
                        </div>
                    </div>
                    <div class="col-6 mb-3">
                        <div class="text-center">
                            <i class="fas fa-chart-pie fa-3x text-info mb-2"></i>
                            <h6>Pandas Analytics</h6>
                            <small class="text-muted">Data insights</small>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<style>
    .hero-section {
        animation: fadeInUp 0.8s ease-out;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .feature-list i {
        font-size: 1.2rem;
    }
    
    .btn {
        transition: all 0.3s ease;
    }
    
    .btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
</style>
{% endblock %}
'''
with open(r'c:\5 mini projects\python project\smart-task-manager\app\templates\index.html','w',encoding='utf-8') as f:
    f.write(content)
print('WROTE INDEX')