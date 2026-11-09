import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Project } from '../../../core/models/project.model';
import { ProjectGateway } from '../../../core/ports/project-gateway';

@Component({
  selector: 'app-project-list',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './project-list.component.html',
})
export class ProjectListComponent {
  private readonly projects = inject(ProjectGateway);
  private readonly fb = inject(FormBuilder);

  readonly projectList = signal<Project[]>([]);
  readonly creating = signal(false);

  readonly form = this.fb.nonNullable.group({
    name: ['', Validators.required],
    description: [''],
  });

  constructor() {
    this.reload();
  }

  reload(): void {
    this.projects.list().subscribe((projects) => this.projectList.set(projects));
  }

  createProject(): void {
    if (this.form.invalid) {
      return;
    }
    this.creating.set(true);
    this.projects.create(this.form.getRawValue()).subscribe({
      next: () => {
        this.creating.set(false);
        this.form.reset({ name: '', description: '' });
        this.reload();
      },
      error: () => this.creating.set(false),
    });
  }

  deleteProject(id: number): void {
    this.projects.delete(id).subscribe(() => this.reload());
  }
}
