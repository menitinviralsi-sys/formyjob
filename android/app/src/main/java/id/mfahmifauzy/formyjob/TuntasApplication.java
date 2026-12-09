package id.mfahmifauzy.formyjob;

import android.app.Application;

import id.mfahmifauzy.formyjob.core.common.AppContainer;

public class TuntasApplication extends Application {
    private volatile AppContainer appContainer;

    public AppContainer getAppContainer() {
        AppContainer current = appContainer;
        if (current == null) {
            synchronized (this) {
                current = appContainer;
                if (current == null) {
                    current = new AppContainer(this);
                    appContainer = current;
                }
            }
        }
        return current;
    }
}
