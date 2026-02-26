"""
ResiliScore Backend API
Flask-based REST API for credit risk prediction with Gen AI report generation
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import logging
from datetime import datetime
import traceback

from model_service import ModelService
from ai_report_generator import AIReportGenerator

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
model_service = ModelService()
ai_report_generator = AIReportGenerator()

# ===========================
# ROOT ENDPOINT
# ===========================
@app.route('/', methods=['GET'])
def root():
    """Root endpoint - API information"""
    return jsonify({
        'success': True,
        'message': 'ResiliScore API is running',
        'version': '1.0.0',
        'description': 'Credit Risk Prediction API with Gen AI',
        'frontend_url': 'http://localhost:3000',
        'api_endpoints': {
            'health': '/api/health',
            'models_info': '/api/models/info',
            'predict': '/api/predict (POST)',
            'generate_report': '/api/generate-report (POST)',
            'visualizations': '/api/visualizations'
        },
        'note': 'Please access the web application at http://localhost:3000'
    })

# ===========================
# HEALTH CHECK ENDPOINT
# ===========================
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'models_loaded': model_service.is_ready(),
        'ai_service': ai_report_generator.is_ready()
    })

# ===========================
# MODEL INFO ENDPOINT
# ===========================
@app.route('/api/models/info', methods=['GET'])
def get_models_info():
    """Get information about loaded models"""
    try:
        info = model_service.get_models_info()
        return jsonify({
            'success': True,
            'data': info
        })
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===========================
# PREDICTION ENDPOINT
# ===========================
@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Make credit risk predictions
    Request body: {
        "data": {...},  // Single customer data or array of customers
        "model": "LightGBM" | "best" | "ensemble" | "model_name",  // Optional, defaults to "LightGBM"
        "include_probability": true,  // Optional
        "include_explanation": true  // Optional
    }
    """
    try:
        request_data = request.get_json()
        
        if not request_data or 'data' not in request_data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: data'
            }), 400
        
        customer_data = request_data['data']
        model_choice = request_data.get('model', 'LightGBM')  # Default to LightGBM (best Recall)
        include_probability = request_data.get('include_probability', True)
        include_explanation = request_data.get('include_explanation', False)
        
        # Make prediction
        result = model_service.predict(
            customer_data,
            model_choice=model_choice,
            include_probability=include_probability,
            include_explanation=include_explanation
        )
        
        return jsonify({
            'success': True,
            'data': result,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===========================
# BATCH PREDICTION ENDPOINT
# ===========================
@app.route('/api/predict/batch', methods=['POST'])
def predict_batch():
    """
    Make batch predictions from CSV file
    """
    try:
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400
        
        file = request.files['file']
        model_choice = request.form.get('model', 'LightGBM')  # Default to LightGBM (best Recall)
        
        # Process batch prediction
        result = model_service.predict_batch(file, model_choice=model_choice)
        
        return jsonify({
            'success': True,
            'data': result,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===========================
# AI REPORT GENERATION ENDPOINT
# ===========================
@app.route('/api/report/generate', methods=['POST'])
def generate_report():
    """
    Generate AI-powered credit risk report
    Request body: {
        "prediction_result": {...},  // Prediction result from /api/predict
        "customer_info": {...},  // Optional additional customer context
        "report_type": "detailed" | "summary"  // Optional, defaults to "detailed"
    }
    """
    try:
        request_data = request.get_json()
        
        if not request_data or 'prediction_result' not in request_data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: prediction_result'
            }), 400
        
        prediction_result = request_data['prediction_result']
        customer_info = request_data.get('customer_info', {})
        report_type = request_data.get('report_type', 'detailed')
        
        # Generate AI report
        report = ai_report_generator.generate_report(
            prediction_result=prediction_result,
            customer_info=customer_info,
            report_type=report_type
        )
        
        return jsonify({
            'success': True,
            'data': report,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Report generation error: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===========================
# AI INSIGHTS ENDPOINT
# ===========================
@app.route('/api/insights/generate', methods=['POST'])
def generate_insights():
    """
    Generate AI-powered insights and recommendations
    Request body: {
        "prediction_result": {...},
        "analysis_type": "risk_factors" | "recommendations" | "trends"
    }
    """
    try:
        request_data = request.get_json()
        
        prediction_result = request_data.get('prediction_result', {})
        analysis_type = request_data.get('analysis_type', 'risk_factors')
        
        # Generate insights
        insights = ai_report_generator.generate_insights(
            prediction_result=prediction_result,
            analysis_type=analysis_type
        )
        
        return jsonify({
            'success': True,
            'data': insights,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Insights generation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===========================
# VISUALIZATION ENDPOINTS
# ===========================
@app.route('/api/visualizations/list', methods=['GET'])
def list_visualizations():
    """Get list of available visualizations"""
    try:
        visualizations = model_service.get_available_visualizations()
        return jsonify({
            'success': True,
            'data': visualizations
        })
    except Exception as e:
        logger.error(f"Error listing visualizations: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/visualizations/<filename>', methods=['GET'])
def get_visualization(filename):
    """Get a specific visualization image"""
    try:
        filepath = model_service.get_visualization_path(filename)
        if not os.path.exists(filepath):
            return jsonify({
                'success': False,
                'error': 'Visualization not found'
            }), 404
        
        return send_file(filepath, mimetype='image/png')
    except Exception as e:
        logger.error(f"Error getting visualization: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===========================
# METRICS ENDPOINTS
# ===========================
@app.route('/api/metrics/model', methods=['GET'])
def get_model_metrics():
    """Get model performance metrics"""
    try:
        metrics = model_service.get_model_metrics()
        return jsonify({
            'success': True,
            'data': metrics
        })
    except Exception as e:
        logger.error(f"Error getting metrics: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/metrics/feature-importance', methods=['GET'])
def get_feature_importance():
    """Get feature importance from best model"""
    try:
        model_name = request.args.get('model', 'best')
        importance = model_service.get_feature_importance(model_name)
        return jsonify({
            'success': True,
            'data': importance
        })
    except Exception as e:
        logger.error(f"Error getting feature importance: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===========================
# ERROR HANDLERS
# ===========================
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

# ===========================
# MAIN
# ===========================
if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting ResiliScore API on port {port}")
    logger.info(f"Debug mode: {debug}")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )
