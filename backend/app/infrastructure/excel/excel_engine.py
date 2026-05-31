import pandas as pd
from sqlalchemy.orm import Session
from backend.app.infrastructure.db.models import UserStory, Task, Defect
from typing import BinaryIO, Dict, Any

class ExcelUploadEngine:
    @staticmethod
    def import_project_data(db: Session, project_id: int, file_stream: BinaryIO, filename: str) -> Dict[str, Any]:
        """
        Parses an Excel or CSV file containing user stories, tasks, or defects and imports them.
        Assumed columns: type (story/task/defect), title, description, points/severity, status.
        """
        try:
            if filename.endswith(".csv"):
                df = pd.read_csv(file_stream)
            else:
                df = pd.read_excel(file_stream)
        except Exception as e:
            return {"success": False, "message": f"Failed to parse file: {str(e)}", "imported": 0}

        imported_count = 0
        errors = []

        # Standardize column names to lowercase
        df.columns = [col.lower().strip() for col in df.columns]

        for index, row in df.iterrows():
            try:
                row_type = str(row.get("type", "story")).lower().strip()
                title = str(row.get("title", f"Imported Item {index}")).strip()
                description = str(row.get("description", "")).strip()
                
                if row_type == "defect":
                    severity = str(row.get("severity", "Medium")).strip()
                    status = str(row.get("status", "Open")).strip()
                    
                    defect = Defect(
                        project_id=project_id,
                        title=title,
                        description=description,
                        severity=severity,
                        status=status
                    )
                    db.add(defect)
                    imported_count += 1
                    
                elif row_type == "task":
                    # Tasks require a parent story, we will find or create a generic parent story
                    story_id = row.get("story_id")
                    if not story_id or pd.isna(story_id):
                        # Create default parent story if none provided
                        parent_story = db.query(UserStory).filter(
                            UserStory.project_id == project_id,
                            UserStory.title == "Imported Tasks Parent"
                        ).first()
                        if not parent_story:
                            parent_story = UserStory(
                                project_id=project_id,
                                title="Imported Tasks Parent",
                                description="Parent for imported tasks that had no assigned story",
                                points=0,
                                status="To Do"
                            )
                            db.add(parent_story)
                            db.commit()
                            db.refresh(parent_story)
                        story_id = parent_story.id

                    status = str(row.get("status", "To Do")).strip()
                    task = Task(
                        story_id=int(story_id),
                        title=title,
                        description=description,
                        status=status
                    )
                    db.add(task)
                    imported_count += 1
                    
                else: # Default is story
                    points = int(row.get("points", 3)) if not pd.isna(row.get("points")) else 3
                    status = str(row.get("status", "To Do")).strip()
                    priority = str(row.get("priority", "Medium")).strip()
                    
                    story = UserStory(
                        project_id=project_id,
                        title=title,
                        description=description,
                        points=points,
                        status=status,
                        priority=priority
                    )
                    db.add(story)
                    imported_count += 1

            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")

        if imported_count > 0:
            db.commit()

        return {
            "success": True,
            "imported": imported_count,
            "errors": errors
        }
