"""
UMACAD - Unified Multi-Agent Collaborative Design
Main Entry Point
"""

import sys
import argparse
from pathlib import Path
from loguru import logger
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from core.workflow import UMACADWorkflow


def setup_logging(verbose: bool = False):
    """Configure logging"""
    level = "DEBUG" if verbose else "INFO"
    
    logger.remove()
    logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>"
    )
    logger.add(
        "logs/umacad.log",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days"
    )


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="UMACAD - Transform ideas into manufacturable 3D CAD models"
    )
    
    parser.add_argument(
        'input',
        type=str,
        help='Design description (text)'
    )
    
    parser.add_argument(
        '--image',
        type=str,
        help='Path to sketch or reference image'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config/config.yaml',
        help='Path to configuration file'
    )
    
    parser.add_argument(
        '--non-interactive',
        action='store_true',
        help='Run without user interaction'
    )
    
    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.verbose)
    
    # Display banner
    print("=" * 70)
    print("  UMACAD - Unified Multi-Agent Collaborative Design")
    print("  From Napkin Sketch to Physical Object")
    print("=" * 70)
    print()
    
    try:
        # Initialize workflow
        logger.info("Initializing UMACAD workflow...")
        workflow = UMACADWorkflow(config_path=args.config)
        
        # Run workflow
        logger.info(f"Processing design request: {args.input}")
        results = workflow.run(
            user_input=args.input,
            image_path=args.image,
            interactive=not args.non_interactive
        )
        
        # Display results
        if results['success']:
            print("\n" + "=" * 70)
            print("  SUCCESS!")
            print("=" * 70)
            print(f"\nSession ID: {results['session_id']}")
            print(f"\nDesign: {results['design_brief'].design_title}")
            print(f"Description: {results['design_brief'].design_description}")
            
            print(f"\nConstruction completed in {len(results['construction_plan'].tasks)} steps")
            
            print("\nExported Files:")
            for fmt, path in results['exported_files'].items():
                print(f"  {fmt.upper()}: {path}")
            
            print("\nRenderings:")
            for view, path in results['renders'].items():
                print(f"  {view}: {path}")
            
            print("\n✓ Your 3D model is ready for manufacturing!")
            
        else:
            print("\n" + "=" * 70)
            print("  WORKFLOW INCOMPLETE")
            print("=" * 70)
            print(f"\n{results.get('message', 'Unknown error')}")
    
    except KeyboardInterrupt:
        print("\n\nWorkflow interrupted by user.")
        sys.exit(1)
    
    except Exception as e:
        logger.exception("Fatal error in workflow")
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
