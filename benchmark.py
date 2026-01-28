import pandas as pd
import time
import os
from loguru import logger
from core.workflow import UMACADWorkflow

# CONFIGURATION
OUTPUT_CSV = "benchmark_results.csv"
TEST_PROMPTS = [
    # SIMPLE
    "A calibration cube 20x20x20mm",
    "A solid cylinder with radius 10mm and height 50mm",
    "A flat plate 100x100x5mm with a 10mm hole in the center",
    
    # MEDIUM
    "L-shaped bracket with 50mm arms and 5mm thickness",
    "Hollow pipe with outer radius 20mm, inner radius 15mm, length 100mm",
    "A washer with outer diameter 20mm and inner diameter 8mm",
    
    # HARD (These might fail - that's okay, we need to know WHY)
    "A flange with 4 bolt holes arranged in a circle",
    "A box with a removable lid",
    "A gear with 10 teeth"
]

def run_benchmark():
    # 1. Initialize Workflow ONCE (Simulate a server)
    logger.info("⚙️ Initializing Workflow for Benchmark...")
    try:
        workflow = UMACADWorkflow("config/config.yaml")
    except Exception as e:
        logger.critical(f"Setup failed: {e}")
        return

    results = []

    print(f"\n🚀 STARTING BENCHMARK: {len(TEST_PROMPTS)} Designs\n")

    for i, prompt in enumerate(TEST_PROMPTS):
        print(f"--- Test {i+1}/{len(TEST_PROMPTS)}: '{prompt}' ---")
        
        start_time = time.time()
        status = "FAILED"
        error_msg = ""
        steps_count = 0
        
        try:
            # Run Non-Interactive (Full Autopilot)
            output = workflow.run(
                user_input=prompt,
                interactive=False
            )
            
            if output['success']:
                status = "SUCCESS"
                steps_count = len(output['construction_plan'].tasks)
            else:
                status = "FAILED"
                error_msg = output.get('message', 'Unknown Error')

        except Exception as e:
            status = "CRASHED"
            error_msg = str(e)
            
        duration = round(time.time() - start_time, 2)
        
        # Log Result
        print(f"   👉 Result: {status} ({duration}s)")
        
        results.append({
            "Test_ID": i+1,
            "Prompt": prompt,
            "Status": status,
            "Duration_Seconds": duration,
            "Steps": steps_count,
            "Error_Details": error_msg
        })
        
        # Save incrementally (so if it crashes, you don't lose data)
        df = pd.DataFrame(results)
        df.to_csv(OUTPUT_CSV, index=False)

    print(f"\n✅ BENCHMARK COMPLETE. Results saved to {OUTPUT_CSV}")

if __name__ == "__main__":
    run_benchmark()