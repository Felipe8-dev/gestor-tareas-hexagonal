import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, map } from 'rxjs';
import { environment } from '../../../environments/environment';
import { CreateProjectRequest, Project } from '../models/project.model';
import { ProjectGateway } from '../ports/project-gateway';

interface ProjectApiDto {
  id: number;
  name: string;
  description: string;
  owner_id: number;
  created_at: string;
}

function toProject(dto: ProjectApiDto): Project {
  return {
    id: dto.id,
    name: dto.name,
    description: dto.description,
    ownerId: dto.owner_id,
    createdAt: dto.created_at,
  };
}

/** Driven adapter: implements ProjectGateway against the Django REST API. */
@Injectable()
export class HttpProjectGateway extends ProjectGateway {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = `${environment.apiBaseUrl}/projects`;

  list(): Observable<Project[]> {
    return this.http.get<ProjectApiDto[]>(`${this.baseUrl}/`).pipe(map((dtos) => dtos.map(toProject)));
  }

  get(id: number): Observable<Project> {
    return this.http.get<ProjectApiDto>(`${this.baseUrl}/${id}/`).pipe(map(toProject));
  }

  create(request: CreateProjectRequest): Observable<Project> {
    return this.http.post<ProjectApiDto>(`${this.baseUrl}/`, request).pipe(map(toProject));
  }

  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${id}/`);
  }
}
