package com.company.indexer;

import com.sun.source.tree.AnnotationTree;
import com.sun.source.tree.ClassTree;
import com.sun.source.tree.CompilationUnitTree;
import com.sun.source.tree.MethodInvocationTree;
import com.sun.source.tree.MethodTree;
import com.sun.source.tree.ModifiersTree;
import com.sun.source.tree.Tree;
import com.sun.source.tree.VariableTree;
import com.sun.source.util.JavacTask;
import com.sun.source.util.SourcePositions;
import com.sun.source.util.TreePathScanner;
import com.sun.source.util.TreeScanner;
import com.sun.source.util.Trees;

import javax.tools.JavaCompiler;
import javax.tools.JavaFileObject;
import javax.tools.StandardJavaFileManager;
import javax.tools.StandardLocation;
import javax.tools.ToolProvider;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

public final class JavaAstIndexer {
    private JavaAstIndexer() {
    }

    public static void main(String[] args) throws IOException {
        if (args.length != 1) {
            emitError("Usage: JavaAstIndexer <source-root>");
            System.exit(2);
        }

        Path root = Path.of(args[0]).toAbsolutePath().normalize();
        if (!Files.isDirectory(root)) {
            emitError("Source root is not a directory: " + root);
            System.exit(2);
        }

        List<Path> javaFiles;
        try (var stream = Files.walk(root)) {
            javaFiles = stream
                    .filter(path -> Files.isRegularFile(path) && path.toString().endsWith(".java"))
                    .collect(Collectors.toList());
        }

        if (javaFiles.isEmpty()) {
            emitWarning("No Java files found under " + root);
            return;
        }

        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        if (compiler == null) {
            emitError("JDK compiler is not available. Run with a JDK, not a JRE.");
            System.exit(3);
        }

        try (StandardJavaFileManager fileManager = compiler.getStandardFileManager(null, null, null)) {
            fileManager.setLocationFromPaths(StandardLocation.SOURCE_PATH, List.of(root));
            Iterable<? extends JavaFileObject> files = fileManager.getJavaFileObjectsFromPaths(javaFiles);
            JavacTask task = (JavacTask) compiler.getTask(
                    null,
                    fileManager,
                    diagnostic -> emitWarning(diagnostic.getMessage(null)),
                    List.of("-proc:none"),
                    null,
                    files
            );
            Iterable<? extends CompilationUnitTree> units = task.parse();
            Trees trees = Trees.instance(task);
            SourcePositions sourcePositions = trees.getSourcePositions();
            for (CompilationUnitTree unit : units) {
                new Scanner(root, unit, sourcePositions).scan(unit, null);
            }
        }
    }

    private static final class Scanner extends TreePathScanner<Void, Void> {
        private final Path root;
        private final CompilationUnitTree unit;
        private final SourcePositions positions;
        private final ArrayDeque<String> classStack = new ArrayDeque<>();
        private String packageName = "";
        private int methodDepth = 0;

        Scanner(Path root, CompilationUnitTree unit, SourcePositions positions) {
            this.root = root;
            this.unit = unit;
            this.positions = positions;
            if (unit.getPackageName() != null) {
                this.packageName = unit.getPackageName().toString();
            }
        }

        @Override
        public Void visitClass(ClassTree node, Void unused) {
            if (node.getSimpleName().contentEquals("")) {
                return super.visitClass(node, unused);
            }
            String simpleName = node.getSimpleName().toString();
            String qualifiedName = packageName.isEmpty() ? simpleName : packageName + "." + simpleName;
            if (!classStack.isEmpty()) {
                qualifiedName = classStack.peekLast() + "$" + simpleName;
            }
            classStack.addLast(qualifiedName);
            JsonObject json = baseJson("CLASS", node);
            json.add("name", simpleName);
            json.add("qualified_name", qualifiedName);
            json.add("package", packageName);
            json.add("kind", kind(node));
            json.add("annotations", annotations(node.getModifiers()));
            json.add("extends", node.getExtendsClause() == null ? null : node.getExtendsClause().toString());
            json.add("implements", expressions(node.getImplementsClause()));
            emit(json);
            super.visitClass(node, unused);
            classStack.removeLast();
            return null;
        }

        @Override
        public Void visitMethod(MethodTree node, Void unused) {
            String owner = classStack.peekLast();
            if (owner == null) {
                return super.visitMethod(node, unused);
            }
            methodDepth++;
            List<JsonObject> calls = new ArrayList<>();
            new TreeScanner<Void, Void>() {
                @Override
                public Void visitMethodInvocation(MethodInvocationTree invocation, Void unused) {
                    JsonObject call = new JsonObject();
                    String select = invocation.getMethodSelect().toString();
                    String scope = null;
                    String name = select;
                    int dot = select.lastIndexOf('.');
                    if (dot >= 0) {
                        scope = select.substring(0, dot);
                        name = select.substring(dot + 1);
                    }
                    call.add("scope", scope);
                    call.add("name", name);
                    call.add("raw", select);
                    call.add("line", line(invocation));
                    calls.add(call);
                    return super.visitMethodInvocation(invocation, unused);
                }
            }.scan(node.getBody(), null);

            String name = node.getName().toString();
            boolean constructor = name.equals("<init>");
            String methodName = constructor ? simpleClassName(owner) : name;
            JsonObject json = baseJson("METHOD", node);
            json.add("name", methodName);
            json.add("qualified_name", owner + "." + methodName);
            json.add("class_qualified_name", owner);
            json.add("signature", signature(methodName, node.getParameters()));
            json.add("return_type", node.getReturnType() == null ? null : node.getReturnType().toString());
            json.add("constructor", constructor);
            json.add("parameters", parameters(node.getParameters()));
            json.add("annotations", annotations(node.getModifiers()));
            json.add("calls", calls);
            emit(json);
            Void result = super.visitMethod(node, unused);
            methodDepth--;
            return result;
        }

        @Override
        public Void visitVariable(VariableTree node, Void unused) {
            String owner = classStack.peekLast();
            if (owner != null && methodDepth == 0) {
                JsonObject json = baseJson("FIELD", node);
                json.add("name", node.getName().toString());
                json.add("class_qualified_name", owner);
                json.add("type_name", node.getType() == null ? null : node.getType().toString());
                json.add("annotations", annotations(node.getModifiers()));
                emit(json);
            }
            return super.visitVariable(node, unused);
        }

        private JsonObject baseJson(String type, Tree tree) {
            JsonObject json = new JsonObject();
            json.add("type", type);
            json.add("file", relativeFile());
            json.add("start_line", line(tree));
            json.add("end_line", endLine(tree));
            return json;
        }

        private String relativeFile() {
            Path path = Path.of(unit.getSourceFile().toUri()).toAbsolutePath().normalize();
            try {
                return root.relativize(path).toString().replace('\\', '/');
            } catch (IllegalArgumentException ex) {
                return path.toString();
            }
        }

        private int line(Tree tree) {
            long pos = positions.getStartPosition(unit, tree);
            if (pos < 0) {
                return -1;
            }
            return (int) unit.getLineMap().getLineNumber(pos);
        }

        private int endLine(Tree tree) {
            long pos = positions.getEndPosition(unit, tree);
            if (pos < 0) {
                return -1;
            }
            return (int) unit.getLineMap().getLineNumber(pos);
        }
    }

    private static String kind(ClassTree node) {
        if (node.getKind() == Tree.Kind.INTERFACE) {
            return "INTERFACE";
        }
        if (node.getKind() == Tree.Kind.ENUM) {
            return "ENUM";
        }
        if (node.getKind() == Tree.Kind.ANNOTATION_TYPE) {
            return "ANNOTATION";
        }
        return "CLASS";
    }

    private static String simpleClassName(String qualifiedName) {
        int dot = qualifiedName.lastIndexOf('.');
        String simple = dot >= 0 ? qualifiedName.substring(dot + 1) : qualifiedName;
        int nested = simple.lastIndexOf('$');
        return nested >= 0 ? simple.substring(nested + 1) : simple;
    }

    private static String signature(String methodName, List<? extends VariableTree> params) {
        return methodName + "(" + params.stream()
                .map(param -> param.getType() == null ? "" : param.getType().toString())
                .collect(Collectors.joining(",")) + ")";
    }

    private static List<JsonObject> annotations(ModifiersTree modifiers) {
        List<JsonObject> values = new ArrayList<>();
        for (AnnotationTree annotation : modifiers.getAnnotations()) {
            String raw = annotation.toString();
            String name = annotation.getAnnotationType().toString();
            JsonObject json = new JsonObject();
            json.add("name", name.contains(".") ? name.substring(name.lastIndexOf('.') + 1) : name);
            json.add("raw", raw);
            if (raw.contains("(") && raw.endsWith(")")) {
                json.add("arguments", raw.substring(raw.indexOf('(') + 1, raw.length() - 1));
            }
            values.add(json);
        }
        return values;
    }

    private static List<String> expressions(List<? extends Tree> expressions) {
        return expressions.stream().map(Object::toString).collect(Collectors.toList());
    }

    private static List<JsonObject> parameters(List<? extends VariableTree> params) {
        List<JsonObject> values = new ArrayList<>();
        for (VariableTree param : params) {
            JsonObject json = new JsonObject();
            json.add("name", param.getName().toString());
            json.add("type", param.getType() == null ? null : param.getType().toString());
            values.add(json);
        }
        return values;
    }

    private static void emitWarning(String message) {
        JsonObject json = new JsonObject();
        json.add("type", "WARNING");
        json.add("message", message);
        emit(json);
    }

    private static void emitError(String message) {
        JsonObject json = new JsonObject();
        json.add("type", "ERROR");
        json.add("message", message);
        emit(json);
    }

    private static void emit(JsonObject json) {
        System.out.println(json.toJson());
    }

    private static final class JsonObject {
        private final List<String> entries = new ArrayList<>();

        void add(String key, String value) {
            entries.add(quote(key) + ":" + (value == null ? "null" : quote(value)));
        }

        void add(String key, int value) {
            entries.add(quote(key) + ":" + value);
        }

        void add(String key, boolean value) {
            entries.add(quote(key) + ":" + value);
        }

        void add(String key, List<?> values) {
            String joined = values.stream().map(JsonObject::valueToJson).collect(Collectors.joining(","));
            entries.add(quote(key) + ":[" + joined + "]");
        }

        String toJson() {
            return "{" + String.join(",", entries) + "}";
        }

        private static String valueToJson(Object value) {
            if (value == null) {
                return "null";
            }
            if (value instanceof JsonObject jsonObject) {
                return jsonObject.toJson();
            }
            if (value instanceof Number || value instanceof Boolean) {
                return value.toString();
            }
            return quote(value.toString());
        }

        private static String quote(String value) {
            StringBuilder builder = new StringBuilder("\"");
            for (int i = 0; i < value.length(); i++) {
                char ch = value.charAt(i);
                switch (ch) {
                    case '"' -> builder.append("\\\"");
                    case '\\' -> builder.append("\\\\");
                    case '\n' -> builder.append("\\n");
                    case '\r' -> builder.append("\\r");
                    case '\t' -> builder.append("\\t");
                    default -> builder.append(ch);
                }
            }
            builder.append('"');
            return builder.toString();
        }
    }
}
