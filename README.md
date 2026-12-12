# Volleyball Team Generator

A modern web application for automatic and fair volleyball team selection.

## Features

- **Participant Management**: Easily add, edit and remove participants
- **Smart Team Selection**: Algorithm that automatically divides participants into teams
- **Responsive Interface**: Works seamlessly on desktop and mobile devices
- **Dark Theme**: Modern interface with dark mode support
- **Team Colors**: Teams identified by distinct colors

## Getting Started

### Prerequisites
- Node.js version specified in `.nvmrc` (for example, run `nvm install` and `nvm use`)
- pnpm version specified by `packageManager` in `package.json`

### Installation and Setup

1. **Navigate to the project directory**:
   ```bash
   cd sorteio-volei
   ```

2. **Install dependencies** (if needed):
   ```bash
   pnpm install --frozen-lockfile
   ```

3. **Start the development server**:
   ```bash
   pnpm run dev
   ```

4. **Access the application**:
   Open your browser and go to `http://localhost:5173`

### Validation

Run `pnpm test --run`, `pnpm lint`, and `pnpm build` before submitting changes. The build regenerates `public/sitemap.xml`. CI runs these checks on the primary Node version and a newer compatibility version for pull requests.

## Technologies

- **React**: JavaScript framework for user interface
- **Vite**: Modern build tool
- **Tailwind CSS**: CSS framework for styling
- **ShadcnUI / RadixUI**: Pre-built interface components
- **Lucide Icons**: Modern icon library

## Project Structure

```
volleyball-team-generator/
├── src/
│   ├── components/ui/     # UI components
│   ├── App.jsx           # Main component
│   ├── App.css           # Application styles
│   └── main.jsx          # Entry point
├── public/               # Public files
├── package.json          # Project dependencies
└── README.md            # This file
```

## Contributing

This application was developed to be simple and effective. Improvement suggestions are always welcome! Please submit your suggestions as Issues.

---

**Developed with ❤️ to simplify volleyball game organization**


### Pull request previews

GitHub Pages stays on the **GitHub Actions** source. Once the workflows are on
`main`, a PR from a branch in this repository gets a public preview at
`/preview/pr-<number>/` and a link in the PR discussion after deployment.
Preview builds have read-only repository access. The Pages workflow publishes
their static output alongside a fresh build of `main`; it does not execute PR
code. Fork PRs are not deployed.

Each deployment only includes the current revisions of open PRs. Closing or
merging a PR triggers a fresh deployment without its preview. Preview build
artifacts expire after 30 days; rerun the preview build if an open PR still
needs an expired preview. The preview is marked `noindex`, does not send
production analytics, and keeps its test roster separate from the production
roster in the browser. Do not enter real names in a preview.
