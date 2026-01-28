import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from dotenv import load_dotenv
from core.workflow import UMACADWorkflow

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Initialize the workflow ONCE when the app starts
print("Initializing AI Workflow...")
try:
    # We use the config file location relative to this app.py
    workflow = UMACADWorkflow(config_path='config/config.yaml')
    print("AI Ready!")
except Exception as e:
    print(f"Error initializing workflow: {e}")
    print("Make sure you have your API keys set in your environment variables!")

@app.route('/')
def home():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    """Handle the generation request"""
    data = request.json
    prompt = data.get('prompt')

    if not prompt:
        return jsonify({'success': False, 'error': 'Please describe what you want to build!'})

    try:
        print(f"Received prompt: {prompt}")
        
        # Run the workflow in NON-INTERACTIVE mode
        results = workflow.run(
            user_input=prompt,
            interactive=False
        )

        if results['success']:
            # Get paths for the outputs
            stl_path = results['exported_files'].get('stl')
            
            # Helper to make path relative to the root folder for serving via Flask
            def get_rel_path(full_path):
                # This converts absolute paths or relative paths like "./outputs/..." 
                # into just "outputs/..." so the web server can find them.
                return os.path.relpath(full_path, os.getcwd())

            # Prepare response data
            response_data = {
                'success': True,
                'design_title': results['design_brief'].design_title,
                # The frontend will request these files via the /files/ route
                'stl_url': f"/files/{get_rel_path(stl_path)}",
                'renders': {
                    view: f"/files/{get_rel_path(path)}" 
                    for view, path in results['renders'].items()
                }
            }
            return jsonify(response_data)
        else:
            return jsonify({'success': False, 'error': 'The AI could not build that object. Try a simpler description.'})

    except Exception as e:
        print(f"Error during generation: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/files/<path:filename>')
def serve_files(filename):
    """
    Serve files from the root directory (allows accessing outputs/...)
    WARNING: In production, serve specific folders only for security.
    """
    return send_from_directory('.', filename)

if __name__ == '__main__':
    print("Starting Flask server at http://localhost:5000")
    app.run(debug=True, port=5000)