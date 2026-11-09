import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, map } from 'rxjs';
import { environment } from '../../../environments/environment';
import { CreateTaskRequest, Task, TaskStatus } from '../models/task.model';
import { TaskGateway } from '../ports/task-gateway';

interface TaskApiDto {
  id: number;
  title: string;
  description: string;
  status: TaskStatus;
  project_id: number;
  assignee_id: number | null;
  created_at: string;
  updated_at: string;
}

function toTask(dto: TaskApiDto): Task {
  return {
    id: dto.id,
    title: dto.title,
    description: dto.description,
    status: dto.status,
    projectId: dto.project_id,
    assigneeId: dto.assignee_id,
    createdAt: dto.created_at,
    updatedAt: dto.updated_at,
  };
}

/** Driven adapter: implements TaskGateway against the Django REST API. */
@Injectable()
export class HttpTaskGateway extends TaskGateway {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiBaseUrl;

  listByProject(projectId: number): Observable<Task[]> {
    return this.http
      .get<TaskApiDto[]>(`${this.baseUrl}/projects/${projectId}/tasks/`)
      .pipe(map((dtos) => dtos.map(toTask)));
  }

  create(projectId: number, request: CreateTaskRequest): Observable<Task> {
    return this.http
      .post<TaskApiDto>(`${this.baseUrl}/projects/${projectId}/tasks/`, request)
      .pipe(map(toTask));
  }

  changeStatus(taskId: number, status: TaskStatus): Observable<Task> {
    return this.http
      .patch<TaskApiDto>(`${this.baseUrl}/tasks/${taskId}/status/`, { status })
      .pipe(map(toTask));
  }

  assign(taskId: number, assigneeId: number | null): Observable<Task> {
    return this.http
      .patch<TaskApiDto>(`${this.baseUrl}/tasks/${taskId}/assignment/`, { assignee_id: assigneeId })
      .pipe(map(toTask));
  }

  delete(taskId: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/tasks/${taskId}/`);
  }
}
