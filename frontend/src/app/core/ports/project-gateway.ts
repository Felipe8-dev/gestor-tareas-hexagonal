import { Observable } from 'rxjs';
import { CreateProjectRequest, Project } from '../models/project.model';

/**
 * Port: the contract components depend on to work with projects.
 *
 * Mirrors the backend's hexagonal ports -- feature components inject
 * this abstract class, never the concrete HTTP adapter directly, so
 * the data source (REST today, something else tomorrow) can change
 * without touching a single component (Dependency Inversion).
 */
export abstract class ProjectGateway {
  abstract list(): Observable<Project[]>;
  abstract get(id: number): Observable<Project>;
  abstract create(request: CreateProjectRequest): Observable<Project>;
  abstract delete(id: number): Observable<void>;
}
