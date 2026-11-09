import { Observable } from 'rxjs';
import { CreateTaskRequest, Task, TaskStatus } from '../models/task.model';

/** Port: the contract components depend on to work with tasks. */
export abstract class TaskGateway {
  abstract listByProject(projectId: number): Observable<Task[]>;
  abstract create(projectId: number, request: CreateTaskRequest): Observable<Task>;
  abstract changeStatus(taskId: number, status: TaskStatus): Observable<Task>;
  abstract assign(taskId: number, assigneeId: number | null): Observable<Task>;
  abstract delete(taskId: number): Observable<void>;
}
